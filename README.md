# Gandiva

A 10 to 15 minute browser adventure in which you are Arjuna. Built with Three.js; no build step.

**Put it online:** upload everything in this folder to a GitHub repository, then turn on Pages (Settings, Pages, Deploy from a branch, main, root).
On a phone, open the link and choose "Add to Home screen" to install it. After the first visit it also works offline.

**Run it on your computer:** `npx serve` or `python -m http.server` in this folder, then open the address shown. Opening index.html by double-click will not work.

After changing any file, raise the number in the first line of `sw.js` so that players get the new version.

- `js/story.js`: chapters, dialogue, lotus places
- `js/main.js`: controls, fights, camera, screens
- `js/world.js`, `js/places.js`: land, city, fort, mountain
- `js/men.js`, `js/people.js`: people and how they move
- `js/herds.js`, `js/beasts.js`: animals
- `js/film.js`: glow, shadows and film colour

Licences: LICENSES.txt
