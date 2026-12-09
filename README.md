# PIJUSH

Personal website of Pijush Chakraborty.

A minimal, text-first personal site inspired by the editorial restraint of Paco Coursey's personal site. The homepage keeps a short introduction, a two-column index for building and writing, a Now section, and direct contact links. Long-form writing lives on the same site.

## Live site

https://tejas-mk2.github.io/PIJUSH/

## Writing

- [Will AI end the world before 2030?](https://tejas-mk2.github.io/PIJUSH/writing/ai-before-2030.html) — a research-backed essay about AI risks, expert estimates and what can responsibly be said about the 2030 timeline.
- [Are we still thinking for ourselves?](https://tejas-mk2.github.io/PIJUSH/writing/thinking-for-ourselves.html) — an evidence-led essay about generative AI, learning, critical thinking and independent judgement.

Sources are linked directly in each article.

## Implementation

- Semantic HTML and responsive CSS
- No JavaScript, framework, build step, animation library, analytics or tracking
- White and charcoal monochrome palette
- Narrow reading column and understated typography
- Long-form articles use the same visual system as the homepage
- Reduced-motion and keyboard-focus support

## Preview locally

```bash
python3 -m http.server 4173
```

Open http://127.0.0.1:4173/.

## Quality checks

```bash
python3 scripts/check_site.py
```

GitHub Actions validates the site and deploys it to GitHub Pages after changes reach `main`.

## Contact

- GitHub: https://github.com/TEJAS-MK2
- Instagram: https://www.instagram.com/404__error_try_again/
- Email: omarchyhyprland@gmail.com
