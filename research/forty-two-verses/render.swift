import Foundation
import PDFKit
import AppKit
// usage: render <pdf> <page(1-based)> <out.png> [scale] [x0 y0 x1 y1 as fractions from top-left]
let a = CommandLine.arguments
guard a.count >= 4, let doc = PDFDocument(url: URL(fileURLWithPath: a[1])) else { print("cannot open"); exit(1) }
let pageNo = Int(a[2])!
guard let page = doc.page(at: pageNo-1) else { print("no page; count=\(doc.pageCount)"); exit(1) }
let scale = a.count > 4 ? CGFloat(Double(a[4])!) : 2.0
let box = page.bounds(for: .mediaBox)
var crop = CGRect(x: 0, y: 0, width: box.width, height: box.height)
if a.count >= 9 {
    let x0 = CGFloat(Double(a[5])!), y0 = CGFloat(Double(a[6])!), x1 = CGFloat(Double(a[7])!), y1 = CGFloat(Double(a[8])!)
    crop = CGRect(x: x0*box.width, y: (1-y1)*box.height, width: (x1-x0)*box.width, height: (y1-y0)*box.height)
}
let w = Int(crop.width*scale), h = Int(crop.height*scale)
let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: w, pixelsHigh: h, bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
let ctx = NSGraphicsContext(bitmapImageRep: rep)!
NSGraphicsContext.current = ctx
let cg = ctx.cgContext
cg.setFillColor(NSColor.white.cgColor)
cg.fill(CGRect(x: 0, y: 0, width: w, height: h))
cg.scaleBy(x: scale, y: scale)
cg.translateBy(x: -crop.minX - box.minX, y: -crop.minY - box.minY)
page.draw(with: .mediaBox, to: cg)
let data = rep.representation(using: .png, properties: [:])!
try! data.write(to: URL(fileURLWithPath: a[3]))
print("pages=\(doc.pageCount) box=\(box.width)x\(box.height) out=\(w)x\(h)")
