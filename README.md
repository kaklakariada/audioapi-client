# audioapi-client

Client for audioapi

## Python client

### Initial Setup

Create a config file with your subscriptions:

```py
base_folder = "/tmp/downloads"
base_url = "<audio api baseUrl>"
stream_base_url = "<stream base url>"
subscriptions = [
    {"title": "<title1>", "targetFolder": f"{base_folder}/path1"},
    {"title": "<title2>", "targetFolder": f"{base_folder}/path2"},
    {"titleRegex": r"<title3>\s*:?", "targetFolder": f"{base_folder}/path3"}
]
```

Use `title` for exact matches or `titleRegex` for a regular expression matched against the full broadcast title.

### Run

```sh
poetry run download
```

List all available broadcasts:

```sh
poetry run list-broadcasts
```

### Run Tests

```sh
poetry run pytest
```

### Run Type & Style Checker

```sh
poetry run nox -s check
```

### Run Formatter

```sh
poetry run nox -s fix
```

### Check for Updated Dependencies

```sh
poetry show --outdated
```

Update to latest compatible version:

```sh
poetry update
```