# Autonomous Systems Lab website

Static site for the Autonomous Systems Lab, College of Computing and AI, UAE University. Hosts on GitHub Pages with no build server.

## Edit content
All content lives in `data/`:
- `tracks.json` — the five research tracks, their photos and papers
- `people.json` — leadership, faculty, postdocs and students (photos in `assets/team/`)
- `news.json` — news items (photos in `assets/img/`)
- `partners.json` — partner names and logo files (in `assets/logos/`)

Then rebuild the site: `python3 build.py` (Python 3, no packages needed) and commit the generated `.html` files.

Set the lab's contact email in `build.py` (`LAB_EMAIL`) so the Join form opens an email to it.

## Publish on GitHub Pages
Push this folder to a repository, then Settings → Pages → Deploy from branch → `main` / root.

## Credits
Landscape photos are from Wikimedia Commons (credited in the footer). Event photos © Autonomous Systems Lab. Partner logos belong to their owners.
