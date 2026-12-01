# Academic Resource Hub

A course-material library for university students. Teachers and approved class representatives upload files, and students find them by course, semester or material type.

![Student view of the material library showing three course files and their download buttons](docs/visuals/library.png)

*The original Flask application running locally with two demo accounts and three sample files.*

[Watch the 9-second walkthrough](docs/visuals/walkthrough.gif) · [View a filtered search](docs/visuals/search.png) · [View the account approval screen](docs/visuals/approval.png)

## From registration to download

| Person | What they can do |
| --- | --- |
| Administrator | Review pending student and teacher registrations, approve or reject accounts, and remove resources. |
| Teacher or class representative | Sign in after approval, upload a file and describe it with course and semester information. |
| Student | Browse the library, combine search filters and download a matching file. |

In the recorded run, a teacher uploaded three materials. A student searched for `CSE 201`, saw only *Data Structures*, and downloaded the same PDF the teacher had uploaded.

<details>
<summary>See the account and resource workflow</summary>

![Registration branches into approval or rejection; approved users can browse and eligible roles can upload](docs/visuals/resource-flow.png)

</details>

## How the application stores a resource

Flask checks the signed-in user's role and serves Jinja pages. Browser JavaScript requests the library and search results. SQLAlchemy stores the course information and uploader reference in the application's local SQLite database. The file itself goes into the upload directory. [Flask routes](app.py) · [Data models](models.py)

![Browser, Flask routes, templates, resource metadata and uploaded files](docs/visuals/architecture.png)

<details>
<summary>See the database ER diagram</summary>

![Student and teacher records and the optional uploader references on each resource](docs/visuals/entities.png)

A resource holds a reference to its student or teacher uploader. Both references are nullable in the schema. The upload handler sets one according to the active session.

</details>

## Running and deployment

The original deployment notes cover packaging the Flask app with Docker on Windows and running it in a Linux VM. The screenshots above come from a separate local Python run. [Setup guide](docs/SETUP.md) · [VM deployment walkthrough](DEPLOYMENT.md) · [Dockerfile](Dockerfile)
