import AppKit

// Draws the 1024x1024 app icon: vermilion gradient + white checkboxes
let size = 1024.0
let img = NSImage(size: NSSize(width: size, height: size))
img.lockFocus()
let inset = 100.0
let rect = NSRect(x: inset, y: inset, width: size - inset * 2, height: size - inset * 2)
let shape = NSBezierPath(roundedRect: rect, xRadius: 185, yRadius: 185)

NSGraphicsContext.current?.saveGraphicsState()
let shadow = NSShadow()
shadow.shadowColor = NSColor.black.withAlphaComponent(0.3)
shadow.shadowOffset = NSSize(width: 0, height: -12)
shadow.shadowBlurRadius = 28
shadow.set()
NSColor(red: 1, green: 0.29, blue: 0.11, alpha: 1).setFill()
shape.fill()
NSGraphicsContext.current?.restoreGraphicsState()

NSGradient(starting: NSColor(red: 1, green: 0.45, blue: 0.2, alpha: 1),
           ending: NSColor(red: 0.88, green: 0.2, blue: 0.08, alpha: 1))!.draw(in: shape, angle: -90)

// Three rows: checkbox + line
let rows = 3
for i in 0..<rows {
    let y = 640.0 - Double(i) * 190.0
    let box = NSRect(x: 250, y: y, width: 120, height: 120)
    let bp = NSBezierPath(roundedRect: box, xRadius: 28, yRadius: 28)
    NSColor.white.setFill()
    if i < 2 {
        bp.fill()
        let tick = NSBezierPath()
        tick.move(to: NSPoint(x: box.minX + 28, y: box.midY + 2))
        tick.line(to: NSPoint(x: box.minX + 52, y: box.minY + 30))
        tick.line(to: NSPoint(x: box.maxX - 24, y: box.maxY - 28))
        tick.lineWidth = 20
        tick.lineCapStyle = .round
        tick.lineJoinStyle = .round
        NSColor(red: 0.88, green: 0.2, blue: 0.08, alpha: 1).setStroke()
        tick.stroke()
    } else {
        bp.lineWidth = 16
        NSColor.white.setStroke()
        bp.stroke()
    }
    let line = NSBezierPath(roundedRect: NSRect(x: 420, y: y + 40, width: i == 2 ? 230 : 330, height: 40), xRadius: 20, yRadius: 20)
    NSColor.white.withAlphaComponent(i < 2 ? 0.65 : 1).setFill()
    line.fill()
}
img.unlockFocus()

let rep = NSBitmapImageRep(data: img.tiffRepresentation!)!
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
