from pathlib import Path
from typing import Annotated, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator

__all__ = ["DEMOS", "Camera", "Light", "Material", "Object", "Scene", "demo"]
Scalar = Annotated[float, Field(ge=-1e5, le=1e5)]
Vector = tuple[Scalar, Scalar, Scalar]
Channel = Annotated[float, Field(ge=0, le=255)]
RGB = tuple[Channel, Channel, Channel]
Unit = Annotated[float, Field(ge=0, le=1)]
Reflectance = tuple[Unit, Unit, Unit]
Box = tuple[Scalar, Scalar, Scalar, Scalar]
Color = Annotated[str, Field(pattern=r"^#[0-9a-fA-F]{6}$")]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, allow_inf_nan=False)


class Camera(Record):
    eye: Vector = (2.8, 2.15, 8)
    target: Vector = (0, 0, 0)
    up: Vector = (0, 1, 0)
    dp: Scalar = 8
    near: Scalar = 0.1
    far: Scalar = 100
    window: Box = (-3.2, 3.2, -2.4, 2.4)
    viewport: Box | None = None
    projection: Literal["perspective", "parallel"] = "perspective"

    @model_validator(mode="after")
    def valid(self):
        if not 1e-8 <= self.near < self.far or self.dp < 1e-8:
            raise ValueError("Use near menor que far, com near e DP a partir de 1e-8.")
        for box in (self.window, self.viewport):
            if box and (box[1] - box[0] < 1e-6 or box[3] - box[2] < 1e-6):
                raise ValueError(
                    "Cada máximo da janela e viewport deve superar o mínimo."
                )
        if np.linalg.norm(np.cross(self.up, np.subtract(self.eye, self.target))) < 1e-9:
            raise ValueError(
                "Separe VRP e alvo e escolha um vetor vertical não paralelo à visão."
            )
        return self


class Light(Record):
    position: Vector = (-3, 5, 5)
    ambient: RGB = (110, 120, 140)
    intensity: RGB = (220, 215, 200)


class Material(Record):
    color: Color = "#ffffff"
    ka: Reflectance = (0.62, 0.62, 0.62)
    kd: Reflectance = (0.86, 0.86, 0.86)
    ks: Reflectance = (0.42, 0.42, 0.42)
    shine: float = Field(default=36, gt=0, le=4096)
    texture: str = Field(default="", max_length=2_000_000)


class Object(Record):
    name: str = Field(default="Perfil", max_length=64, min_length=1)
    position: Vector = (0, 0, 0)
    rotation: Vector = (0, 0, 0)
    scale: float = Field(default=1, gt=0, le=1000)
    material: Material = Material()
    axis: Literal["x", "y", "z"] = "y"
    slices: int = Field(default=30, ge=3, le=512, strict=True)
    profile: tuple[tuple[Scalar, Scalar], ...] = Field(
        default=((0, -1), (1, -1), (1, 1), (0, 1)), min_length=2, max_length=256
    )
    obj: str = Field(default="", max_length=2_000_000)

    @model_validator(mode="after")
    def valid(self):
        if any(r < 0 for r, h in self.profile) or not any(r for r, h in self.profile):
            raise ValueError("Use raios não negativos e ao menos um raio positivo.")
        if any(a == b for a, b in zip(self.profile, self.profile[1:], strict=False)):
            raise ValueError("Remova pontos consecutivos iguais.")
        return self


class Scene(Record):
    name: str = "Cena"
    objects: tuple[Object, ...] = Field(default=(), max_length=24)
    camera: Camera = Camera()
    light: Light = Light()
    mode: Literal["wire", "xray", "flat", "gouraud", "phong", "normals", "depth"] = (
        "phong"
    )
    correct: bool = True
    cull: bool = True
    studio: bool = False
    background: Color = "#202630"

    @model_validator(mode="after")
    def budget(self):
        if (
            sum(
                len(o.obj.splitlines()) if o.obj else len(o.profile) * o.slices
                for o in self.objects
            )
            > 100000
        ):
            raise ValueError(
                "Reduza a malha para até 100 mil pontos de perfil × fatias ou linhas OBJ."
            )
        return self


DEMOS = {p.stem: p for p in sorted(Path(__file__).with_name("scenes").glob("*.json"))}


def demo(name="atelier"):
    return Scene.model_validate_json(DEMOS[name].read_bytes())
