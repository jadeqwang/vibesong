"""Blend painted RGBA texels in premultiplied linear light."""
import numpy as np
from PIL import Image


def mix(original, corrected, strength):
    source = np.asarray(original)
    target = np.asarray(corrected)
    output = source.copy()
    changed = (source != target).any(2)
    old = source[changed].astype(float) / 255
    new = target[changed].astype(float) / 255

    def linear(srgb):
        return np.where(srgb <= .04045, srgb / 12.92, ((srgb + .055) / 1.055)**2.4)

    old_weight = (1 - strength) * old[:, 3:]
    new_weight = strength * new[:, 3:]
    alpha = old_weight + new_weight
    color = (old_weight * linear(old[:, :3]) + new_weight * linear(new[:, :3]))
    color /= np.maximum(alpha, 1.e-10)
    srgb = np.where(color <= .0031308, 12.92 * color, 1.055 * color**(1/2.4) - .055)
    rgba = np.column_stack([np.clip(srgb, 0, 1), alpha])
    output[changed] = np.rint(255 * rgba).astype('u1')
    return Image.fromarray(output)
