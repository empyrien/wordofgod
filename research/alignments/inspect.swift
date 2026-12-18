import Foundation
import CoreGraphics
import ImageIO
let a = CommandLine.arguments
let p = URL(fileURLWithPath:a[1]) as CFURL
let img = CGImageSourceCreateImageAtIndex(CGImageSourceCreateWithURL(p,nil)!,0,nil)!
let x0 = Double(a[2])!, y0 = Double(a[3])!
let mag = Double(a[4])!, winw=Int(a[5])!, winh=Int(a[6])!
let turns = a[8].split(separator:",").map{Double($0)!}
let cols = Int(a[9])!
let w = winw * cols
let h = winh * ((turns.count+cols-1) / cols)
let ctx = CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w,space:CGColorSpaceCreateDeviceGray(),bitmapInfo:CGImageAlphaInfo.none.rawValue)!
ctx.setFillColor(gray:1,alpha:1)
ctx.fill(CGRect(x:0,y:0,width:w,height:h))
ctx.interpolationQuality = .high
let v = Double(a[10])!
// Optional centres for inspecting separately ruled entries on a page.
let xs = a.count>11 ? a[11].split(separator:",").map{Double($0)!} : []
let ys = a.count>12 ? a[12].split(separator:",").map{Double($0)!} : []
for (i,t) in turns.enumerated() {
  let xc = xs.isEmpty ? x0 : xs[i]
  let yc = ys.isEmpty ? y0 : ys[i]
  let x=Double(winw*(i%cols)), y=Double(h-winh*(1+i/cols))
  ctx.saveGState()
  ctx.clip(to:CGRect(x:x+3,y:y+3,width:Double(winw-6),height:Double(winh-6)))
  ctx.translateBy(x:x+Double(winw)/2,y:y+Double(winh)/2)
  ctx.scaleBy(x:mag,y:mag)
  ctx.translateBy(x:0,y:-v)
  ctx.rotate(by:-t * Double.pi/180)
  ctx.draw(img,in:CGRect(x:-xc,y:yc-Double(img.height),width:Double(img.width),height:Double(img.height)))
  ctx.restoreGState()
}
let dest = CGImageDestinationCreateWithURL(URL(fileURLWithPath:a[7]) as CFURL, "public.png" as CFString, 1, nil)!
CGImageDestinationAddImage(dest,ctx.makeImage()!,nil)
if !CGImageDestinationFinalize(dest) { exit(2) }
