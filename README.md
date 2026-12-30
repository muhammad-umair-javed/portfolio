# Muhammad Umair Javed

Robotics portfolio: manipulation, robot learning, perception and control projects in ROS 2.

Live site: https://muhammad-umair-javed.github.io/portfolio/

## Editing

- `content/site.yml`: home page text and contact links
- `content/projects/*.md`: one file per project. `short` is the line in the lists, `thumb` the list picture, `clip` an optional short loop. Set `draft: true` to hide a project.
- `content/experience.yml`, `content/about.yml`: the Background page
- `content/cv.pdf`, `content/resume.pdf`: linked from the home page when present
- `content/media/certificates/`: a "View certificate" link shows only when its file exists
- `content/media/`: pictures and videos. List pictures are 640 x 480.

Build and preview:

    pip install -r requirements.txt
    python3 build.py
    python3 -m http.server -d site 8000

Pushing to `main` publishes the site.
