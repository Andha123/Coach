import UIKit
import Capacitor

// SwiftUI owns the window. Do NOT implement scene(_:openURLContexts:) here: it would take URL delivery
// away from App.swift's .onOpenURL. This class only handles the Home Screen quick actions from Info.plist
// (trening, idag, skann) and sends them down the same road as links, so the web code has one entry point.
class SceneDelegate: UIResponder, UIWindowSceneDelegate {
    func scene(_ scene: UIScene, willConnectTo session: UISceneSession, options connectionOptions: UIScene.ConnectionOptions) {
        if let item = connectionOptions.shortcutItem {
            apne(item)
        }
    }

    func windowScene(
        _ windowScene: UIWindowScene,
        performActionFor shortcutItem: UIApplicationShortcutItem,
        completionHandler: @escaping (Bool) -> Void
    ) {
        completionHandler(apne(shortcutItem))
    }

    @discardableResult
    private func apne(_ item: UIApplicationShortcutItem) -> Bool {
        guard let url = URL(string: "no.andha.coach://" + item.type) else { return false }
        // Capacitor holds the link until the web view is ready.
        SceneDelegateProxy.shared.handle(openURL: url)
        return true
    }
}
