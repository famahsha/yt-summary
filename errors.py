"""Our own error types, so the app can give clear messages."""


class VideoNotAccessible(Exception):
    """The video is private, removed or restricted. No backup can help."""


class NoSpeech(Exception):
    """The video has no speech (e.g. music only). Never make a fake summary."""