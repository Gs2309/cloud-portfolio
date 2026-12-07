Portfolio background theme update

1. Replace:
   app/static/css/public.css
   with public_css_theme_update_v2.css (rename it to public.css).

2. Copy the two SVG files into:
   app/static/images/

   Keep these exact filenames:
   - portfolio-bg-light.svg
   - portfolio-bg-dark.svg

3. The CSS expects the images at ../images/ relative to app/static/css/.

The stylesheet preserves the existing layout and responsive rules. Theme changes:
- Light: stronger soft-ivory overlay so the copper artwork stays behind the text.
- Dark: deep teal/navy palette with cyan and amber accents; removes the purple/magenta theme.
