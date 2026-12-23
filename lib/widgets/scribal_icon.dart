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

  // ───────── 4. Listen — shofar (ram's horn, cf. Joshua 6) ──────
  // Redrawn Dec 2026 from the ear+waves draft. The shofar carries
  // the "listen / hear the trumpet" register from scripture (Num
  // 10, Josh 6, Lev 25) and reads as unique against the other
  // glyphs — no other tile uses a curved horn silhouette.
  void _drawListen(Canvas c, Paint p) {
    // Horn body: curved from narrow mouthpiece (bottom-left) up and
    // over, flaring to the bell (upper-right).
    final outer = Path()
      ..moveTo(5, 18)                          // mouthpiece opening
      ..cubicTo(3, 14, 4, 7, 10, 5)            // left curve climbing
      ..cubicTo(14, 4, 18, 5, 20, 8)           // crown + bell start
      ..lineTo(17.5, 10)                       // bell top edge
      ..cubicTo(14, 9, 10, 10, 8, 14)          // inner curve down
      ..cubicTo(7, 16, 7, 17, 7.5, 18)         // under the bell
      ..close();
    c.drawPath(outer, p);
    // Mouthpiece rim: a short line at the narrow end.
    final rim = Path()
      ..moveTo(4.5, 18.5)
      ..lineTo(8, 18.5);
    c.drawPath(rim, p);
    // Two breath lines emerging from the bell (sounding).
    final b1 = Path()
      ..moveTo(21, 6.5)
      ..lineTo(22.5, 5);
    c.drawPath(b1, p);
    final b2 = Path()
      ..moveTo(19.5, 4.5)
      ..lineTo(20, 2.5);
    c.drawPath(b2, p);
  }

  // ───────── 5. Maps — folded parchment map with a cross-mark ───
  // Redrawn Dec 2026 from the compass-in-circle draft. The circled
  // rose read as a modern logo; a folded map with a destination
  // cross is a clearer scriptural signal (biblical geography,
  // "the way marked out"). Shape: an unfolded parchment with two
  // vertical fold creases + a cross ✠ marking a place.
  void _drawMaps(Canvas c, Paint p) {
    // Outer parchment with slightly angled top + bottom (hand-held
    // feel rather than ruled rectangle).
    final sheet = Path()
      ..moveTo(3.5, 6)
      ..lineTo(9, 5)
      ..lineTo(15, 6)
      ..lineTo(20.5, 5)
      ..lineTo(20.5, 18)
      ..lineTo(15, 19)
      ..lineTo(9, 18)
      ..lineTo(3.5, 19)
      ..close();
    c.drawPath(sheet, p);
    // Two fold creases (vertical, through the two inner points).
    final fold1 = Path()
      ..moveTo(9, 5)
      ..lineTo(9, 18);
    c.drawPath(fold1, p);
    final fold2 = Path()
      ..moveTo(15, 6)
      ..lineTo(15, 19);
    c.drawPath(fold2, p);
    // Destination cross-mark ✠ in the right-hand panel.
    final crossV = Path()
      ..moveTo(17.5, 9.5)
      ..lineTo(17.5, 14.5);
    c.drawPath(crossV, p);
    final crossH = Path()
      ..moveTo(15.5, 12)
      ..lineTo(19.5, 12);
    c.drawPath(crossH, p);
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

  // ───────── 8. Kids — Noah's ark silhouette ────────────────────
  // Redrawn Dec 2026 from the open-book+star draft. The Star of
  // David overlapped the pages and competed visually; Noah's ark
  // is the single most-recognised kids'-Bible symbol in the
  // category. Shape: a curved hull with a small cabin + roof on
  // top, and a mast as the vertical anchor line.
  void _drawKids(Canvas c, Paint p) {
    // Hull — a shallow boat curve.
    final hull = Path()
      ..moveTo(3, 15)
      ..quadraticBezierTo(4, 20, 9, 20)
      ..lineTo(15, 20)
      ..quadraticBezierTo(20, 20, 21, 15)
      ..lineTo(3, 15)
      ..close();
    c.drawPath(hull, p);
    // Two hull plank lines (giving the boat a woven/timber feel).
    final plank = Path()
      ..moveTo(4.5, 17.4)
      ..lineTo(19.5, 17.4);
    c.drawPath(plank, p);
    // Cabin base (deck house).
    final cabin = Path()
      ..moveTo(8, 15)
      ..lineTo(8, 10)
      ..lineTo(16, 10)
      ..lineTo(16, 15);
    c.drawPath(cabin, p);
    // Pitched roof above the cabin.
    final roof = Path()
      ..moveTo(7, 10)
      ..lineTo(12, 6)
      ..lineTo(17, 10)
      ..close();
    c.drawPath(roof, p);
    // Small cross at the apex (ark as foreshadow of the cross).
    final apexV = Path()
      ..moveTo(12, 4)
      ..lineTo(12, 7);
    c.drawPath(apexV, p);
    final apexH = Path()
      ..moveTo(10.6, 5.2)
      ..lineTo(13.4, 5.2);
    c.drawPath(apexH, p);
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
