// Render the registered repository mark into a macOS app-icon canvas.
// Usage: swift scripts/render_macos_icon.swift <repo-mark.png> <icon.png>
import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

let arguments = CommandLine.arguments
precondition(arguments.count == 3, "Expected input and output PNG paths")
let input = URL(fileURLWithPath: arguments[1]) as CFURL
let output = URL(fileURLWithPath: arguments[2]) as CFURL
let source = CGImageSourceCreateWithURL(input, nil)!
let mark = CGImageSourceCreateImageAtIndex(source, 0, nil)!
precondition(mark.width == mark.height, "Repository mark must be square")
let size = 1024
let edge = CGFloat(mark.width) * 0.022
let crop = CGRect(x: edge, y: edge, width: CGFloat(mark.width) - 2 * edge,
                  height: CGFloat(mark.height) - 2 * edge).integral
let clippedMark = mark.cropping(to: crop)!
let context = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8,
                        bytesPerRow: size * 4, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
context.clear(CGRect(x: 0, y: 0, width: size, height: size))
let inset = CGRect(x: 100, y: 100, width: 824, height: 824)
let path = CGPath(roundedRect: inset, cornerWidth: 185, cornerHeight: 185, transform: nil)
context.addPath(path)
context.clip()
context.interpolationQuality = .high
context.draw(clippedMark, in: inset)
let destination = CGImageDestinationCreateWithURL(output, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(destination, context.makeImage()!, nil)
precondition(CGImageDestinationFinalize(destination), "Cannot write icon PNG")
