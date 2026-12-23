import Foundation
import Capacitor
import HealthKit

/// Apple Helse for Coach: les kroppsvekt, skriv og slett egne styrkeøkter. Ingenting annet leses eller skrives.
/// Kalles fra src/ios.js som «CoachHelse». Tider går som millisekunder siden 1970 (som Date.now()).
@objc(HelsePlugin)
public class HelsePlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "HelsePlugin"
    public let jsName = "CoachHelse"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "beOmTilgang", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "lesVekt", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "skrivOkt", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "slettOkt", returnType: CAPPluginReturnPromise)
    ]

    private let store = HKHealthStore()
    private let vektType = HKQuantityType(.bodyMass)
    private let oktType = HKObjectType.workoutType()

    /// { vekt: Bool, okt: Bool } -> { okt: Bool }. Apple forteller aldri om lesing ble avslått, bare om skriving er lov.
    @objc func beOmTilgang(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable() else {
            call.unavailable("Apple Helse finnes ikke på denne enheten")
            return
        }
        let skriv: Set<HKSampleType> = call.getBool("okt", false) ? [oktType] : []
        let les: Set<HKObjectType> = call.getBool("vekt", false) ? [vektType] : []
        store.requestAuthorization(toShare: skriv, read: les) { [weak self] ferdig, feil in
            guard let self = self, ferdig else {
                call.reject("Fikk ikke spurt om tilgang", "TILGANG", feil)
                return
            }
            call.resolve(["okt": self.store.authorizationStatus(for: self.oktType) == .sharingAuthorized])
        }
    }

    /// { fra: ms } -> { vekter: [{ kg, tid }] }, eldste først.
    @objc func lesVekt(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable() else {
            call.unavailable("Apple Helse finnes ikke på denne enheten")
            return
        }
        let fra = Date(timeIntervalSince1970: call.getDouble("fra", 0) / 1000)
        let filter = HKQuery.predicateForSamples(withStart: fra, end: nil, options: .strictStartDate)
        let eldst = NSSortDescriptor(key: HKSampleSortIdentifierStartDate, ascending: true)
        let sporring = HKSampleQuery(
            sampleType: vektType, predicate: filter, limit: 1000, sortDescriptors: [eldst]
        ) { _, treff, feil in
            if let feil = feil {
                call.reject("Kunne ikke lese vekt", "LESING", feil)
                return
            }
            let kilo = HKUnit.gramUnit(with: .kilo)
            let vekter: [JSObject] = (treff as? [HKQuantitySample] ?? []).map { vekt in
                [
                    "kg": vekt.quantity.doubleValue(for: kilo),
                    "tid": (vekt.startDate.timeIntervalSince1970 * 1000).rounded()
                ]
            }
            call.resolve(["vekter": vekter])
        }
        store.execute(sporring)
    }

    /// { id, start: ms, slutt: ms }. En økt som alt er skrevet med samme id, byttes ut.
    @objc func skrivOkt(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable(), store.authorizationStatus(for: oktType) == .sharingAuthorized else {
            call.reject("Coach har ikke lov til å lagre økter i Apple Helse", "TILGANG")
            return
        }
        guard let id = call.getString("id"), let fraMs = call.getDouble("start"), let tilMs = call.getDouble("slutt") else {
            call.reject("Mangler id, start eller slutt", "UGYLDIG")
            return
        }
        let start = Date(timeIntervalSince1970: fraMs / 1000)
        let slutt = Date(timeIntervalSince1970: tilMs / 1000)
        guard slutt > start, slutt <= Date().addingTimeInterval(60), slutt.timeIntervalSince(start) <= 6 * 3600 else {
            call.reject("Ugyldig tidsrom", "UGYLDIG")
            return
        }
        // Feiler slettingen (for eksempel fordi det ikke finnes noen gammel), skrives økta likevel.
        store.deleteObjects(of: oktType, predicate: filter(for: id)) { [weak self] _, _, _ in
            self?.skriv(id: id, start: start, slutt: slutt, call: call)
        }
    }

    /// { id }. Sletter bare økter Coach selv har skrevet.
    @objc func slettOkt(_ call: CAPPluginCall) {
        guard HKHealthStore.isHealthDataAvailable(), let id = call.getString("id") else {
            call.reject("Mangler id", "UGYLDIG")
            return
        }
        store.deleteObjects(of: oktType, predicate: filter(for: id)) { ok, _, feil in
            if ok {
                call.resolve()
            } else {
                call.reject("Kunne ikke slette økta", "SLETTING", feil)
            }
        }
    }

    private func filter(for id: String) -> NSPredicate {
        NSCompoundPredicate(andPredicateWithSubpredicates: [
            HKQuery.predicateForObjects(from: HKSource.default()),
            HKQuery.predicateForObjects(withMetadataKey: HKMetadataKeyExternalUUID, operatorType: .equalTo, value: id)
        ])
    }

    private func skriv(id: String, start: Date, slutt: Date, call: CAPPluginCall) {
        let oppsett = HKWorkoutConfiguration()
        oppsett.activityType = .traditionalStrengthTraining
        let bygger = HKWorkoutBuilder(healthStore: store, configuration: oppsett, device: nil)
        func feilet(_ feil: Error?) {
            bygger.discardWorkout()
            call.reject("Kunne ikke lagre økta i Apple Helse", "SKRIVING", feil)
        }
        bygger.beginCollection(withStart: start) { ok, feil in
            guard ok else { return feilet(feil) }
            bygger.addMetadata([HKMetadataKeyExternalUUID: id]) { ok, feil in
                guard ok else { return feilet(feil) }
                bygger.endCollection(withEnd: slutt) { ok, feil in
                    guard ok else { return feilet(feil) }
                    bygger.finishWorkout { _, feil in
                        if let feil = feil {
                            call.reject("Kunne ikke lagre økta i Apple Helse", "SKRIVING", feil)
                        } else {
                            call.resolve()
                        }
                    }
                }
            }
        }
    }
}
