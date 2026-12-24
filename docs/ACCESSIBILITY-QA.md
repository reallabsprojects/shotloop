# ShotLoop demo accessibility QA / آزمون دسترسی‌پذیری
24 December 2026. [Issue #1](https://github.com/reallabsprojects/shotloop/issues/1).

## Verified findings
The published demo was tested via keyboard in desktop cloud Chrome (1348×936; exact cloud version unavailable). FA/RTL → EN/LTR → FA/RTL, Tab and reverse Tab, Enter/Space and B2 selection worked. Repeated in an isolated Windows Chrome 159.0.8154.113 headless profile on the exact public base `10d88ad587278455232ea61d3ab93e321abeff89`, at 1280×800, 390×844 and 320×568 CSS viewports, both languages.

The original blue #6691ff focus indicator on the cream #f8f5ec demo background measured 2.73:1, below the 3:1 focus-visibility target used for this check. Both sample-opening buttons and the report link exhibited it in all six cases.

Changed only the light demo focus-visible outline color to #0840ce, retaining the existing 3px outline, offset and brighter ring on dark sections.

| Check | Result |
| --- | --- |
| Six desktop/mobile-size × FA/EN checks on the corrected CSS | 6/6 pass |
| Focus indicator on cream | 7.31:1 |
| Minimum measured focus contrast across 15 controls | 6.53:1 |
| Minimum control-text contrast (image wordmark excluded) | 6.61:1 |
| Logical tab order, reverse, FA/EN switch, selected B2 retention | Pass |
| Horizontal overflow | None in these viewport tests |
| Linux offline suite | 24/24; includes original technical media timing fixtures |

The two openings and all synthetic metrics are unchanged. B2 remains 14 sends per 1,000 reached, 6.5 seconds watch time. Existing RC1 release links and standalone skill remain unchanged.

## Repeat manually
Open the official demo (or `docs/index.html` from a local server). Use Tab from the header through the language selector, hero links, both sample buttons, report link, download/guide/brandbook/checksum/license and GitHub. Use Space on B1/B2, Shift+Tab back to the language control, Space to switch languages, verify direction and selection; repeat at desktop and narrow widths. Check the focus outline against its adjacent backdrop, and that content does not need horizontal scroll. Run `python -m unittest discover -s tests -v`.

## Limits
Responsive viewports are not physical phones. No real account, customer, screen-reader, complete WCAG audit or actual Windows FFmpeg media test. Windows tools were not on PATH. This is a website/source-only fix, not a new Python runtime feature, not a release claim about unsupported media, and not a growth guarantee. Original visual assets remain subject to NOTICE and excluded from MIT.
