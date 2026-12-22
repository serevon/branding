// usage: outline <font.ttf> <text> <weight|0> <size> <tracking-em>
// prints: <advance-width>\n<svg path d> with the baseline at y = 0
import CoreText
import Foundation

let a = CommandLine.arguments
let url = URL(fileURLWithPath: a[1]) as CFURL
let text = a[2], weight = Double(a[3])!, size = CGFloat(Double(a[4])!), tracking = CGFloat(Double(a[5])!)
guard let descs = CTFontManagerCreateFontDescriptorsFromURL(url) as? [CTFontDescriptor], let base = descs.first else { fatalError("font") }
var desc = base
if weight > 0 {
    let wght = 0x77676874 // 'wght'
    desc = CTFontDescriptorCreateCopyWithAttributes(base, [kCTFontVariationAttribute: [wght: weight]] as CFDictionary)
}
let font = CTFontCreateWithFontDescriptor(desc, size, nil)
var chars = Array(text.utf16), glyphs = [CGGlyph](repeating: 0, count: chars.count)
CTFontGetGlyphsForCharacters(font, &chars, &glyphs, chars.count)
var advances = [CGSize](repeating: .zero, count: glyphs.count)
CTFontGetAdvancesForGlyphs(font, .horizontal, glyphs, &advances, glyphs.count)

var d = "", x: CGFloat = 0
func f(_ v: CGFloat) -> String { String(format: "%.2f", Double(v)) }
for (i, g) in glyphs.enumerated() {
    if let p = CTFontCreatePathForGlyph(font, g, nil) {
        p.applyWithBlock { el in
            let e = el.pointee, pts = e.points
            func P(_ k: Int) -> String { "\(f(pts[k].x + x)) \(f(-pts[k].y))" }
            switch e.type {
            case .moveToPoint: d += "M\(P(0))"
            case .addLineToPoint: d += "L\(P(0))"
            case .addQuadCurveToPoint: d += "Q\(P(0)) \(P(1))"
            case .addCurveToPoint: d += "C\(P(0)) \(P(1)) \(P(2))"
            case .closeSubpath: d += "Z"
            @unknown default: break
            }
        }
    }
    x += advances[i].width + (i < glyphs.count - 1 ? tracking * size : 0)
}
print(f(x)); print(d)
