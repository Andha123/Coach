#!/usr/bin/env python3
"""Sjekker iOS-prosjektet uten Mac: plist-filer, project.pbxproj, ikoner, formålstekster og (hvis tree-sitter-swift finnes) Swift-syntaks.
Dette er IKKE en kompilering. Kjør:  python3 ios-app/valider.py   (Swift-delen: pip install tree-sitter tree-sitter-swift)"""
import json, os, plistlib, re, sys
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ios', 'App'); APP = os.path.join(A, 'App'); feil = []
def sjekk(ok, tx):
    print(('ok    ' if ok else 'FEIL  ') + tx)
    if not ok: feil.append(tx)
def pl(n): return plistlib.load(open(os.path.join(APP, n), 'rb'))
info, ent, priv = pl('Info.plist'), pl('App.entitlements'), pl('PrivacyInfo.xcprivacy')
for k in ('NSCameraUsageDescription', 'NSPhotoLibraryAddUsageDescription', 'NSHealthShareUsageDescription', 'NSHealthUpdateUsageDescription'):
    sjekk(len(info.get(k, '')) > 30, 'Info.plist har ' + k)
sjekk(info.get('ITSAppUsesNonExemptEncryption') is False, 'ITSAppUsesNonExemptEncryption = false')
sjekk(ent == {'com.apple.developer.healthkit': True}, 'entitlements: bare HealthKit')
skjema = info['CFBundleURLTypes'][0]['CFBundleURLSchemes'][0]
sa = open(os.path.join(A, '..', '..', '..', 'src', 'standalone.js'), encoding='utf-8').read()
sjekk("'" + skjema + "://innlogging'" in sa, 'lenkeskjemaet er det samme i Info.plist og standalone.js')
sjekk(priv['NSPrivacyTracking'] is False and all(set(d) == {'NSPrivacyCollectedDataType', 'NSPrivacyCollectedDataTypeLinked', 'NSPrivacyCollectedDataTypePurposes', 'NSPrivacyCollectedDataTypeTracking'} for d in priv['NSPrivacyCollectedDataTypes']), 'PrivacyInfo er fullstendig')
typer = {d['NSPrivacyCollectedDataType'].replace('NSPrivacyCollectedDataType', '') for d in priv['NSPrivacyCollectedDataTypes']}
sjekk(typer == {'EmailAddress', 'Name', 'UserID', 'Health', 'Fitness', 'OtherUserContent', 'ProductInteraction', 'OtherDiagnosticData'}, 'PrivacyInfo har de samme typene som App Privacy-svarene (ikke Device ID: appen har ingen push-adresse)')
p = open(os.path.join(A, 'App.xcodeproj', 'project.pbxproj'), encoding='utf-8').read()
tekst = re.sub(r'"(?:[^"\\]|\\.)*"|/\*.*?\*/', '', p, flags=re.S)
sjekk(all(tekst.count(a) == tekst.count(b) for a, b in ('{}', '()')), 'pbxproj: parenteser går opp')
defs = re.findall(r'^\t\t([0-9A-F]{24}) (?:/\*.*?\*/ )?= \{', p, re.M); brukt = set(re.findall(r'\b[0-9A-F]{24}\b', p))
sjekk(len(defs) == len(set(defs)) and brukt <= set(defs), 'pbxproj: alle id-er finnes én gang')
for f in sorted(x for x in os.listdir(APP) if x.endswith('.swift')): sjekk(p.count(f + ' in Sources */,') == 1, 'pbxproj bygger ' + f)
ic = os.path.join(APP, 'Assets.xcassets', 'AppIcon.appiconset')
for i in json.load(open(os.path.join(ic, 'Contents.json')))['images']:
    b = open(os.path.join(ic, i['filename']), 'rb').read(26); w, h, ct = int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big'), b[25]
    sjekk((w, h) == (1024, 1024) and ('appearances' in i or ct in (0, 2, 3)), 'ikon %s 1024 px%s' % (i['filename'], '' if 'appearances' in i else ', uten alfakanal'))
try:
    import tree_sitter, tree_sitter_swift
    P = tree_sitter.Parser(tree_sitter.Language(tree_sitter_swift.language()))
    for f in sorted(x for x in os.listdir(APP) if x.endswith('.swift')): sjekk(not P.parse(open(os.path.join(APP, f), 'rb').read()).root_node.has_error, 'Swift-syntaks ' + f)
except ImportError: print('hoppet over: Swift-syntaks (tree-sitter-swift mangler)')
sys.exit(1 if feil else 0)
