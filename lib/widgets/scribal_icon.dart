import 'package:flutter/material.dart';

/// Scribal line icons — the first pass of a locked monastic/uncial
/// pictogram family commissioned to replace Material defaults on
/// Home. Single stroke weight matched to Cormorant Garamond's
/// everyday weight, round caps and joins, no fill. Palette-agnostic:
/// the tile wrapper supplies the colour.
///
/// Style rules so future icons (per-book sigils, settings, nav bar)
/// stay coherent:
///   * viewBox 24×24 units; strokeWidth 1.6 at size 24 scales linearly
///   * no filled shapes — line only
///   * no gradients, no rounded-rectangle backgrounds
///   * rounded cap + round join everywhere
///   * one glyph per icon; no decorative sparks/haloes
///   * motif pulled from printed-Bible / scriptorium vocabulary
///     (books, scrolls, flames, seals, tabernacle) — no modern tech
///     (headphones, pin drops, play buttons).
///
/// To iterate on an icon: edit its `_draw…` method. To preview the
/// whole set at once, call [ScribalIconGallery] below.
enum ScribalIcon {
  study,       // book resting on a lectern
  codex,       // bound book, cross on cover
  plan,        // unrolled scroll with ticks
  listen,      // ear with three expanding waves
  maps,        // 4-point compass rose in a circle
  preach,      // scroll with voice-lines above
  prayer,      // candle flame above a thin base
  kids,        // open book with a sabbath star
  allBooks,    // three stacked books (shelf)
}

class ScribalIconWidget extends StatelessWidget {
  const ScribalIconWidget(this.icon, {super.key, this.size = 24, this.color});
  final ScribalIcon icon;
  final double size;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final c = color ?? DefaultTextStyle.of(context).style.color ?? Colors.black;
    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(painter: _ScribalPainter(icon: icon, color: c)),
    );
  }
}

class _ScribalPainter extends CustomPainter {
  _ScribalPainter({required this.icon, required this.color});
  final ScribalIcon icon;
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final s = size.shortestSide / 24.0;
    final paint = Paint()
      ..color = color
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.6 * s
      ..strokeCap = StrokeCap.round
      ..strokeJoin = StrokeJoin.round;

    canvas.save();
    canvas.scale(s, s);
    switch (icon) {
      case ScribalIcon.study:
        _drawStudy(canvas, paint);
        break;
      case ScribalIcon.codex:
        _drawCodex(canvas, paint);
        break;
      case ScribalIcon.plan:
        _drawPlan(canvas, paint);
        break;
      case ScribalIcon.listen:
        _drawListen(canvas, paint);
        break;
      case ScribalIcon.maps:
        _drawMaps(canvas, paint);
        break;
      case ScribalIcon.preach:
        _drawPreach(canvas, paint);
        break;
      case ScribalIcon.prayer:
        _drawPrayer(canvas, paint);
        break;
      case ScribalIcon.kids:
        _drawKids(canvas, paint);
        break;
      case ScribalIcon.allBooks:
        _drawAllBooks(canvas, paint);
        break;
    }
    canvas.restore();
  }

  // ───────── 1. Study — open book on a lectern ──────────────────
  void _drawStudy(Canvas c, Paint p) {
    // Lectern base: an inverted trapezoid foot.
    final foot = Path()
      ..moveTo(8, 21)
      ..lineTo(16, 21);
    c.drawPath(foot, p);
    final stem = Path()
      ..moveTo(12, 21)
      ..lineTo(12, 17);
    c.drawPath(stem, p);
    // Angled desk top (12 units wide).
    final desk = Path()
      ..moveTo(4.5, 16.5)
      ..lineTo(19.5, 16.5);
    c.drawPath(desk, p);
    // Open book resting on the desk — two leaves meeting at centre.
    final leftPage = Path()
      ..moveTo(4.5, 16)
      ..quadraticBezierTo(5, 10, 12, 11)
      ..lineTo(12, 16);
    c.drawPath(leftPage, p);
    final rightPage = Path()
      ..moveTo(19.5, 16)
      ..quadraticBezierTo(19, 10, 12, 11)
      ..lineTo(12, 16);
    c.drawPath(rightPage, p);
  }

  // ───────── 2. Codex — bound book with cross on cover ──────────
  void _drawCodex(Canvas c, Paint p) {
    // Book outline (portrait).
    final cover = Path()
      ..moveTo(6, 3.5)
      ..lineTo(18, 3.5)
      ..lineTo(18, 20.5)
      ..lineTo(6, 20.5)
      ..close();
    c.drawPath(cover, p);
    // Spine seam (thin left margin).
    final seam = Path()
      ..moveTo(8, 3.5)
      ..lineTo(8, 20.5);
    c.drawPath(seam, p);
    // Cross centred on the main cover area.
    final crossV = Path()
      ..moveTo(13.3, 8)
      ..lineTo(13.3, 16);
    c.drawPath(crossV, p);
    final crossH = Path()
      ..moveTo(10.5, 10.6)
      ..lineTo(16, 10.6);
    c.drawPath(crossH, p);
  }

  // ───────── 3. Plan — unrolled scroll with ticks ───────────────
  void _drawPlan(Canvas c, Paint p) {
    // Scroll curls (top + bottom).
    final topCurl = Path()
      ..moveTo(5, 4)
      ..quadraticBezierTo(2.5, 4.5, 4, 7)
      ..quadraticBezierTo(5.5, 9, 7.5, 7)
      ..lineTo(19, 7)
      ..quadraticBezierTo(21, 7, 21, 5.5)
      ..quadraticBezierTo(21, 4, 19, 4)
      ..close();
    c.drawPath(topCurl, p);
    // Middle body.
    final body = Path()
      ..moveTo(5.5, 7)
      ..lineTo(5.5, 17);
    c.drawPath(body, p);
    final bodyR = Path()
      ..moveTo(19.5, 7)
      ..lineTo(19.5, 17);
    c.drawPath(bodyR, p);
    // Bottom curl mirror.
    final bottomCurl = Path()
      ..moveTo(5, 20)
      ..quadraticBezierTo(2.5, 19.5, 4, 17)
      ..quadraticBezierTo(5.5, 15, 7.5, 17)
      ..lineTo(19, 17)
      ..quadraticBezierTo(21, 17, 21, 18.5)
      ..quadraticBezierTo(21, 20, 19, 20)
      ..close();
    c.drawPath(bottomCurl, p);
    // Three small ticks marking items on the list.
    for (var y = 10.0; y <= 14.5; y += 2.2) {
      final tick = Path()
        ..moveTo(9, y)
        ..lineTo(10, y + 0.9)
        ..lineTo(13, y - 1.1);
      c.drawPath(tick, p);
    }
  }

  // ───────── 4. Listen — ear + three sound waves ────────────────
  void _drawListen(Canvas c, Paint p) {
    // Simple ear shape.
    final ear = Path()
      ..moveTo(9, 6)
      ..cubicTo(6, 6, 6, 14, 9, 15)
      ..lineTo(9, 18)
      ..quadraticBezierTo(9, 20, 11, 20)
      ..quadraticBezierTo(13, 20, 13, 17)
      ..quadraticBezierTo(13, 14, 11, 12)
      ..quadraticBezierTo(10, 10, 12, 8)
      ..quadraticBezierTo(13, 6, 11, 6)
      ..close();
    c.drawPath(ear, p);
    // Three arcs expanding to the right (sound).
    for (var i = 0; i < 3; i++) {
      final r = 2.5 + i * 2.2;
      final arc = Path();
      arc.addArc(
        Rect.fromCircle(center: const Offset(14.5, 12), radius: r),
        -0.9,
        1.8,
      );
      c.drawPath(arc, p);
    }
  }

  // ───────── 5. Maps — 4-point compass rose inside a circle ─────
  void _drawMaps(Canvas c, Paint p) {
    final circle = Path()
      ..addOval(Rect.fromCircle(center: const Offset(12, 12), radius: 9));
    c.drawPath(circle, p);
    // 4-point star: two kite shapes crossed.
    final north = Path()
      ..moveTo(12, 3.5)
      ..lineTo(13.3, 12)
      ..lineTo(12, 20.5)
      ..lineTo(10.7, 12)
      ..close();
    c.drawPath(north, p);
    final east = Path()
      ..moveTo(20.5, 12)
      ..lineTo(12, 13.3)
      ..lineTo(3.5, 12)
      ..lineTo(12, 10.7)
      ..close();
    c.drawPath(east, p);
  }

  // ───────── 6. Preach — scroll with voice lines above ──────────
  void _drawPreach(Canvas c, Paint p) {
    // Scroll body (horizontal).
    final body = Path()
      ..addRRect(RRect.fromRectAndRadius(
        const Rect.fromLTWH(5, 14, 14, 6),
        const Radius.circular(1.5),
      ));
    c.drawPath(body, p);
    // Rolled left + right ends.
    final leftRoll = Path()
      ..addOval(Rect.fromCircle(center: const Offset(5, 17), radius: 1.6));
    c.drawPath(leftRoll, p);
    final rightRoll = Path()
      ..addOval(Rect.fromCircle(center: const Offset(19, 17), radius: 1.6));
    c.drawPath(rightRoll, p);
    // Three voice lines radiating from top-centre.
    final centerX = 12.0;
    final baseY = 12.5;
    for (var i = -1; i <= 1; i++) {
      final dx = i * 2.4;
      final line = Path()
        ..moveTo(centerX + dx * 0.4, baseY)
        ..lineTo(centerX + dx, baseY - 6);
      c.drawPath(line, p);
    }
  }

  // ───────── 7. Prayer — candle flame above a thin base ─────────
  void _drawPrayer(Canvas c, Paint p) {
    // Flame: teardrop pointing up.
    final flame = Path()
      ..moveTo(12, 3)
      ..cubicTo(9, 7, 8, 10, 10, 12)
      ..cubicTo(11, 13, 13, 13, 14, 12)
      ..cubicTo(16, 10, 15, 7, 12, 3)
      ..close();
    c.drawPath(flame, p);
    // Inner ember hint — small vertical line.
    final ember = Path()
      ..moveTo(12, 8)
      ..lineTo(12, 11);
    c.drawPath(ember, p);
    // Candle stem.
    final stem = Path()
      ..moveTo(11, 14)
      ..lineTo(11, 18)
      ..lineTo(13, 18)
      ..lineTo(13, 14);
    c.drawPath(stem, p);
    // Base.
    final base = Path()
      ..moveTo(8, 20)
      ..lineTo(16, 20);
    c.drawPath(base, p);
  }

  // ───────── 8. Kids — open book with a sabbath star above ──────
  void _drawKids(Canvas c, Paint p) {
    // Open book as two pages.
    final left = Path()
      ..moveTo(4, 17)
      ..quadraticBezierTo(4, 11, 12, 12)
      ..lineTo(12, 19)
      ..quadraticBezierTo(8, 19, 4, 19.5)
      ..close();
    c.drawPath(left, p);
    final right = Path()
      ..moveTo(20, 17)
      ..quadraticBezierTo(20, 11, 12, 12)
      ..lineTo(12, 19)
      ..quadraticBezierTo(16, 19, 20, 19.5)
      ..close();
    c.drawPath(right, p);
    // 6-point sabbath star above — drawn as two overlapping
    // equilateral triangles (Star of David construction, used
    // scripturally as a shining mark).
    final tri1 = Path()
      ..moveTo(12, 3.5)
      ..lineTo(14.6, 7.8)
      ..lineTo(9.4, 7.8)
      ..close();
    final tri2 = Path()
      ..moveTo(12, 9.5)
      ..lineTo(9.4, 5.2)
      ..lineTo(14.6, 5.2)
      ..close();
    c.drawPath(tri1, p);
    c.drawPath(tri2, p);
  }

  // ───────── 9. All Books — three stacked volumes ───────────────
  void _drawAllBooks(Canvas c, Paint p) {
    // Three horizontal book spines at different widths.
    final volumes = [
      const Rect.fromLTWH(4.5, 16, 15, 4.5),
      const Rect.fromLTWH(6, 10.5, 13, 4.5),
      const Rect.fromLTWH(5, 5, 14, 4.5),
    ];
    for (final r in volumes) {
      c.drawRRect(
        RRect.fromRectAndRadius(r, const Radius.circular(0.8)),
        p,
      );
      // Small spine mark on the left (where a thumb would sit).
      c.drawLine(
        Offset(r.left + 2, r.top + 1.2),
        Offset(r.left + 2, r.bottom - 1.2),
        p,
      );
    }
  }

  @override
  bool shouldRepaint(_ScribalPainter old) =>
      old.icon != icon || old.color != color;
}

/// Preview grid — useful for iterating on glyphs. Not used in production.
class ScribalIconGallery extends StatelessWidget {
  const ScribalIconGallery({super.key, this.color});
  final Color? color;

  @override
  Widget build(BuildContext context) {
    return Wrap(
      spacing: 24,
      runSpacing: 24,
      children: ScribalIcon.values.map((i) {
        return Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            ScribalIconWidget(i, size: 48, color: color),
            const SizedBox(height: 4),
            Text(i.name, style: const TextStyle(fontSize: 11)),
          ],
        );
      }).toList(),
    );
  }
}
