from pathlib import Path
from unicodedata import name

from fastapi import HTTPException

from VideoPlayers.VideoPlayerFactory import create_video_player


class FileFinder:
    def __init__(self, directory):
        self.directory = directory

    def _get_files_in_directory(self, directory: str) -> str:
        entries = sorted(
            entry.name
            for entry in Path(directory).iterdir()
            if not entry.name.startswith(".")
        )
        return "".join(f"{entry}\n" for entry in entries)

    def get_video_file_from_directory(self, name: str):
        pass

    def find_movie(self, name: str) -> str:
        listing = self._get_files_in_directory(self.directory)
        matches = [
            str(Path(self.directory) / filename)
            for filename in listing.splitlines()
            if name.lower() in filename.lower()
        ]

        if len(matches) == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No movies found with the name '{name}' (or similar).",
            )

        if len(matches) > 1:
            raise HTTPException(
                status_code=400,
                detail=f"Multiple movies found with the name '{name}' (or similar): {matches}. Use a more specific name to narrow down the search."
            )

        file_directory = matches[0]
        files = self._get_files_in_directory(file_directory)
        for file in files.splitlines():
            file_path = str(Path(file_directory) / file)
            if file_path.lower().endswith((".srt", ".vtt")):
                continue  # Skip subtitle files

            if create_video_player(file_path).is_supported_file():
                return file_path

        raise HTTPException(
            status_code=404,
            detail=f"No supported movie files found in the directory '{file_directory}'.",
        )

    def find_tv_show(self, name: str, season: int, episode: int):
        listing = self._get_files_in_directory(self.directory)
        matches = [
            str(Path(self.directory) / filename)
            for filename in listing.splitlines()
            if name.lower() in filename.lower()
        ]

        if len(matches) == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No TV shows found with the name '{name}' (or similar).",
            )

        if len(matches) > 1:
            raise HTTPException(
                status_code=400,
                detail=f"Multiple TV shows found with the name '{name}' (or similar): {matches}. Use a more specific name to narrow down the search."
            )

        movie_directory = matches[0]
        seasons = self._get_files_in_directory(movie_directory)

        season_directory = None
        for season_dir in seasons.splitlines():
            if season_dir.endswith(str(season)):
                # Found the correct season directory
                season_directory = str(Path(movie_directory) / season_dir)
                break

        if not season_directory:
            raise HTTPException(
                status_code=404,
                detail=f"No season {season} found for '{name}'.",
            )

        episodes = self._get_files_in_directory(season_directory)

        print("EPISODES:")
        print(episodes.splitlines())
        episode_directory = None
        for episode_file in episodes.splitlines():
            if f"S{season:02d}E{episode:02d}".lower() in episode_file.lower() and not episode_file.lower().endswith((".srt", ".vtt")):
                # Found the correct episode file
                episode_directory = str(Path(season_directory) / episode_file)
                break

        if episode_directory is None:
            raise HTTPException(
                status_code=404,
                detail=f"No episode {episode} found for '{name}' with season {season}.",
            )

        if not create_video_player(episode_directory).is_supported_file():
            raise HTTPException(
                status_code=400,
                detail=f"The file '{episode_directory}' is not a supported movie format.",
            )

        if Path(episode_directory).is_dir():
            raise HTTPException(
                status_code=400,
                detail=f"The path '{episode_directory}' is a directory, not a file.",
            )

        if Path(episode_directory).suffix.lower() in [".srt", ".vtt"]:
            raise HTTPException(
                status_code=400,
                detail=f"The file '{episode_directory}' is a subtitle file, not a video file.",
            )

        if not Path(episode_directory).exists():
            raise HTTPException(
                status_code=404,
                detail=f"The file '{episode_directory}' does not exist.",
            )

        return episode_directory

    def list_items(self):
        listing = self._get_files_in_directory(self.directory)
        return listing.splitlines()

    def list_seasons(self, name: str):
        directory = Path(self.directory) / name

        if not directory.exists() or not directory.is_dir():
            raise HTTPException(
                status_code=404,
                detail=f"No seasons found for TV show '{name}'.",
            )
        
        listing = self._get_files_in_directory(str(directory))
        return listing.splitlines()

    def list_show_for_season(self, name: str, season: int):
        listing = self._get_files_in_directory(self.directory)
        matches = [
            str(Path(self.directory) / filename)
            for filename in listing.splitlines()
            if name.lower() in filename.lower()
        ]

        if len(matches) == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No TV shows found with the name '{name}' (or similar).",
            )

        if len(matches) > 1:
            raise HTTPException(
                status_code=400,
                detail=f"Multiple TV shows found with the name '{name}' (or similar): {matches}. Use a more specific name to narrow down the search."
            )

        movie_directory = matches[0]
        seasons = self._get_files_in_directory(movie_directory)

        season_directory = None
        for season_dir in seasons.splitlines():
            if season_dir.endswith(str(season)):
                # Found the correct season directory
                season_directory = str(Path(movie_directory) / season_dir)
                break

        if not season_directory:
            raise HTTPException(
                status_code=404,
                detail=f"No season {season} found for '{name}'.",
            )

        episodes = self._get_files_in_directory(season_directory)
        return episodes.splitlines()