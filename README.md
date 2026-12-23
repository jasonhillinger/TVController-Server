# Video Selector API

A small FastAPI service for browsing a local movie and TV library, playing media
with VLC, selecting the fullscreen display, switching audio output, and
scheduling a system shutdown.

## Requirements

- Python
- VLC installed and available as the `vlc` command
- Linux command-line tools used by the app: `ls`, `grep`, and `pkill`
- `pactl` for the audio-switching endpoint
- `shutdown` for the shutdown endpoint

The app currently depends on Linux-specific commands. Windows and macOS support
are not implemented.

## Setup

Create and activate a virtual environment, then install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Create a `.env` file in the project directory with paths to your media
directories and the media player to use:

```dotenv
DIRECTORY_MOVIES=/path/to/Movies
DIRECTORY_TVSHOWS=/path/to/TVshows
VIDEO_PLAYER=vlc
HOST=0.0.0.0
PORT=8000
```

Keep `.env` local; it is excluded from Git. Both directory settings are required
when the application starts. `VIDEO_PLAYER` selects the backend; currently,
`vlc` is supported. `HOST` and `PORT` configure the API listener and default
to `0.0.0.0` and `8000`.

The library is expected to use a structure similar to:

```text
Movies/
└── Example.Movie/
    └── Example.Movie.mp4
TVshows/
└── Example.Show/
    └── Season.1/
        └── Example.Show.S01E01.mp4
```

TV episode filenames need to contain the season and episode pattern, such as
`S01E01`, for the play endpoint to find them.

## Run

Start the API from the project directory:

```bash
python main.py
```

Endpoints are grouped into routers in `routers/` by feature; `main.py` registers
those routers with the FastAPI application.

The API is available at `http://127.0.0.1:8000`. FastAPI's interactive API
documentation is at `http://127.0.0.1:8000/docs`.

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/movies/{name}` | Find and play a matching movie. |
| `POST` | `/tv/{name}/{season}/{episode}` | Find and play a TV episode. Season and episode are numbers, e.g. `/tv/Example.Show/1/1`. |
| `POST` | `/video/play` | Resume the configured video player. |
| `POST` | `/video/pause` | Pause the configured video player. |
| `GET` | `/list/{type}` | List top-level entries in the `movies` or `tv` library. |
| `GET` | `/tv/seasons/{name}` | List seasons for a TV show. |
| `GET` | `/tv/seasons/{show_name}/{season}` | List supported episodes for a season; `.srt` and `.vtt` subtitle files are excluded. |
| `POST` | `/screen` | Set the preferred VLC screen using a JSON body. |
| `POST` | `/shutdown` | Schedule the host to shut down in one minute. |
| `GET` | `/audio` | Switch the default audio output to the next available device. |

Set the preferred screen with a JSON body like:

```json
{
  "screen_number": 2
}
```

The value is saved in `settings.json`. If `screen_number` is missing from that
file, playback defaults to screen `3`.

## Tests

Run the endpoint tests with:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

The tests use temporary media/settings files and stub VLC playback, shutdown,
and audio switching; running them does not launch VLC, shut down the computer,
or change the audio device.

## Safety

The playback endpoints launch VLC, `/audio` changes the system's default audio
device, and `/shutdown` schedules a host shutdown. The API has no authentication,
so keep it on a trusted local network and do not expose it directly to the
internet.
