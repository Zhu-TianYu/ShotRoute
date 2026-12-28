from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from .http import ProviderError

FIRST_FRAME = "first_frame"
REFERENCE_IMAGE = "reference_image"
IMAGE_ROLES = (FIRST_FRAME, REFERENCE_IMAGE)


@dataclass(frozen=True)
class ImageInput:
    role: str
    url: str = field(repr=False)


def input_mode(roles: Sequence[str]) -> str:
    if any(role not in IMAGE_ROLES for role in roles) or roles.count(FIRST_FRAME) > 1:
        raise ValueError("Use at most one first_frame and zero or more reference_image inputs")
    if FIRST_FRAME in roles:
        return "first_frame_and_reference" if REFERENCE_IMAGE in roles else FIRST_FRAME
    return REFERENCE_IMAGE if roles else "text-to-video"


def validate_media(
    model: str, roles: Sequence[str], *, max_references: int, combined: bool = False,
    require_reference: bool = False,
) -> None:
    mode = input_mode(roles)
    if require_reference and REFERENCE_IMAGE not in roles:
        raise ProviderError(f"{model} requires a reference image")
    if mode == "first_frame_and_reference" and not combined:
        raise ProviderError(f"{model} does not combine first_frame and reference_image; use reference images only for a cut")
    if roles.count(REFERENCE_IMAGE) > max_references:
        raise ProviderError(f"{model} accepts at most {max_references} reference images")


def validate_image_sources(images: Sequence[ImageInput], *, extra_schemes: tuple[str, ...]) -> None:
    for image in images:
        try:
            source = urlsplit(image.url)
        except ValueError:
            raise ProviderError("Invalid provider image source") from None
        if source.scheme not in ("data", "https", "http", *extra_schemes):
            raise ProviderError("Image source format is not accepted by the selected provider")
