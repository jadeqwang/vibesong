export default {
 "name": "jade32",
 "version": 1,
 "doc": {
  "grid": "32 cols x 44 rows, one cell = one fine voxel (0.4) on the head's front plane. Row 0 = top (y 93.8), row 43 = chin (y 76.2). Column 0 = image-left = the hero's right (+z); column c spans z = (15 - c) * 0.4 .. (16 - c) * 0.4.",
  "rows": "Every block is a list of equal-length strings, one legend character per cell, '.' = leave as is. anchor = [row, col] of the block's top-left cell.",
  "paint": "Order: skin, static blocks, brows state, eyes state (both eyes), mouth state. All states of a layer have the same size, so switching a state = restore the layer box to skin + static, then paint the new block.",
  "eyes": "A state block is the IMAGE-LEFT eye; the image-right eye is the same block mirrored (col c -> 31 - c). Cells whose legend char is in 'aperture' show the eyeball: the state's iris block (iris[state.iris], top-left at 'at' inside the eye block, mirrored for the right eye) where it covers them, otherwise the cell's own material (sclera / scleraShade). States without 'iris' are closed shapes.",
  "look": "look = [x, y] in -1..1, faceRig convention: x > 0 = toward the hero's right (+z, image-left), y > 0 = up. The iris block shifts by dcol = -round(x * look.dx), drow = -round(y * look.dy), clipped by the aperture.",
  "glint": "The catchlight sits at iris 'glint' = [row, col] inside the iris block, moves with the iris and is NOT mirrored (same side in both eyes). If that cell is hidden, it moves to the nearest visible iris cell (Manhattan distance, then upper, then image-left).",
  "blink": "eyes.blink = [[threshold, state], ...]: blink 0..1 replaces an open-type eye state (one with an iris) by the last state whose threshold <= blink; closed-type states ignore blink.",
  "visemes": "visemes maps the engine's lip-sync names to mouth states; 'rest' keeps the emote's own mouth, any other viseme replaces it.",
  "palette": "Material name -> colour; a design's own 'palette' overrides the shared one. The engine adds jitter / AO / edge ring.",
  "shapeProposal": "Not part of the face: a proposed change to the head's jaw, drawn by the preview's 'shape' sheet only."
 },
 "grid": {"cols": 32, "rows": 44, "voxel": 0.4, "yTop": 93.8},
 "shape": {
  "hairline": {"y0": 93.8, "k": 0.2},
  "chin": {"yChin": 76.2, "h": 2.0, "w": 3.2, "k": 0.68, "wCheek": 7.0}
 },
 "palette": {
  "skin": "#f4ceb0",
  "skinShade": "#e2b497",
  "blush": "#f3b9a4",
  "brow": "#2f2628",
  "browSoft": "#6b5750",
  "lash": "#1c1414",
  "sclera": "#f8f2ec",
  "scleraShade": "#d8cdc8",
  "iris": "#4a3027",
  "irisHi": "#7d5644",
  "white": "#ffffff",
  "lip": "#e09a8e",
  "lipD": "#bd7468",
  "mouthIn": "#4a1a1c",
  "tongue": "#d9766e"
 },
 "legend": {
  "b": "brow",
  "B": "browSoft",
  "k": "lash",
  "w": "sclera",
  "e": "scleraShade",
  "I": "iris",
  "i": "irisHi",
  "p": "lash",
  "g": "white",
  "n": "skinShade",
  "r": "blush",
  "U": "lip",
  "L": "lip",
  "H": "blush",
  "D": "lipD",
  "m": "mouthIn",
  "t": "white",
  "T": "tongue"
 },
 "chosen": "C",
 "designs": {
  "A": {
   "label": "A: paper-literal",
   "static": [
    {
     "name": "nose",
     "anchor": [28, 14],
     "rows": [
      "....",
      ".nn."]
    },
    {
     "name": "blushL",
     "anchor": [24, 2],
     "rows": [
      ".rrrrr.",
      "rrrrrrr",
      ".rrrrr."]
    },
    {
     "name": "blushR",
     "anchor": [24, 23],
     "rows": [
      ".rrrrr.",
      "rrrrrrr",
      ".rrrrr."]
    }],
   "brows": {
    "anchor": [8, 0],
    "states": {
     "neutral": [
      "................................",
      "................................",
      "................................",
      ".......................bbbb.....",
      "...Bbbbbbbbb........bbbB...bB...",
      ".........BBB........BBB.........",
      "................................"],
     "innerUp": [
      "................................",
      "................................",
      "........Bbbb........bbbB........",
      "....Bbbbb..............bbbbB....",
      "...bb......................bb...",
      "................................",
      "................................"]
    }
   },
   "eyes": {
    "anchor": [15, 0],
    "mirror": true,
    "aperture": "we",
    "iris": {
     "normal": {
      "at": [2, 4],
      "glint": [1, 3],
      "rows": [
       "IIIII",
       "IpppI",
       "IpppI",
       "IiiiI"]
     }
    },
    "look": {"dx": 2, "dy": 1},
    "blink": [[0.3, "half"], [0.75, "closed"]],
    "states": {
     "open": {
      "iris": "normal",
      "rows": [
       "............",
       "...kkkkkk...",
       "kkkeeeeeek..",
       ".kwwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............",
       "............",
       "............"]
     },
     "soft": {
      "rows": [
       "............",
       "............",
       "............",
       "............",
       ".kk......kk.",
       "..kkkkkkkk..",
       "............",
       "............",
       "............"]
     },
     "smile": {
      "iris": "normal",
      "rows": [
       "............",
       "...kkkkkk...",
       "kkkeeeeeek..",
       ".kwwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............",
       "............",
       "...rrrrr...."]
     }
    }
   },
   "mouth": {
    "anchor": [31, 8],
    "states": {
     "rest": [
      "................",
      "................",
      ".....UUUUUU.....",
      "....UDDDDDDU....",
      "......HHHH......",
      "................",
      "................",
      "................",
      "................",
      "................"],
     "smile": [
      "................",
      "................",
      "...D.UUUUUU.D...",
      "....DDDDDDDD....",
      "......HHHH......",
      "................",
      "................",
      "................",
      "................",
      "................"],
     "sing": [
      "................",
      "......UUUU......",
      ".....UttttU.....",
      ".....DmmmmD.....",
      ".....DmTTmD.....",
      "......HHHH......",
      "................",
      "................",
      "................",
      "................"]
    }
   },
   "palette": {"iris": "#4f3329", "irisHi": "#7d5644"}
  },
  "B": {
   "label": "B: PixelLab sprite up-res",
   "palette": {
    "sclera": "#e4f0f1",
    "scleraShade": "#b4c6d6",
    "iris": "#2a1c1b",
    "irisHi": "#5a3e33",
    "white": "#f4fbff",
    "blush": "#f09f88",
    "lipD": "#cd6851",
    "lip": "#e07d63",
    "browSoft": "#a06a52",
    "brow": "#1c1618"
   },
   "static": [
    {
     "name": "nose",
     "anchor": [31, 14],
     "rows": [
      "rrrr",
      ".nn."]
    },
    {
     "name": "blushL",
     "anchor": [26, 1],
     "rows": [
      ".rrrrrr.",
      "rrrrrrrr",
      "rrrrrrrr",
      ".rrrrrr."]
    },
    {
     "name": "blushR",
     "anchor": [26, 23],
     "rows": [
      ".rrrrrr.",
      "rrrrrrrr",
      "rrrrrrrr",
      ".rrrrrr."]
    }],
   "brows": {
    "anchor": [9, 0],
    "states": {
     "neutral": [
      "................................",
      "................................",
      "................................",
      ".......................bbbb.....",
      "...bbbbbbbbb........bbbBBBBbb...",
      "....BBBBB.......................",
      "................................"],
     "raised": [
      "................................",
      ".......................bbbb.....",
      "...bbbbbbbbb........bbbBBBBbb...",
      "....BBBBB.......................",
      "................................",
      "................................",
      "................................"],
     "innerUp": [
      "................................",
      "................................",
      "........Bbbb........bbbB........",
      "....Bbbbb..............bbbbB....",
      "...bb......................bb...",
      "................................",
      "................................"],
     "furrowed": [
      "................................",
      "................................",
      "................................",
      "...bb......................bb...",
      ".....bbbb..............bbbb.....",
      ".........bbbb......bbbb.........",
      "................................"],
     "oneUp": [
      "................................",
      ".......................bbbb.....",
      "....................bbbBBBBbb...",
      "................................",
      "...bbbbbbbbb....................",
      "....BBBBB.......................",
      "................................"]
    }
   },
   "eyes": {
    "anchor": [16, 0],
    "mirror": true,
    "aperture": "we",
    "iris": {
     "normal": {
      "at": [3, 4],
      "glint": [1, 1],
      "rows": [
       "IIIII",
       "IpppI",
       "IpppI",
       "IpppI",
       ".III."]
     }
    },
    "look": {"dx": 2, "dy": 1},
    "blink": [[0.3, "half"], [0.75, "closed"]],
    "states": {
     "open": {
      "iris": "normal",
      "rows": [
       "............",
       "...kkkkkk...",
       ".kkkkkkkkkk.",
       "kkeeeeeeeek.",
       ".ewwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............"]
     },
     "wide": {
      "iris": "normal",
      "rows": [
       "...kkkkkk...",
       ".kkkkkkkkkk.",
       "kkwwwwwwwwk.",
       ".wwwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............"]
     },
     "smile": {
      "iris": "normal",
      "rows": [
       "............",
       "...kkkkkk...",
       ".kkkkkkkkkk.",
       "kkeeeeeeeek.",
       ".ewwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............",
       "..rrrrrr...."]
     },
     "narrow": {
      "iris": "normal",
      "rows": [
       "............",
       "............",
       "............",
       ".kkkkkkkkkk.",
       "kkeeeeeeeek.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............",
       "............"]
     },
     "half": {
      "iris": "normal",
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "............",
       ".kkkkkkkkkk.",
       "kkeeeeeeeek.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............"]
     },
     "closed": {
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "............",
       "............",
       "............",
       ".kk......kk.",
       "..kkkkkkkk..",
       "............"]
     },
     "soft": {
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "............",
       "...nnnnnn...",
       "............",
       ".kk......kk.",
       "..kkkkkkkk..",
       "............"]
     },
     "happy": {
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "............",
       "...kkkkkk...",
       ".kk......kk.",
       ".k........k.",
       "............",
       "..rrrrrr...."]
     }
    }
   },
   "mouth": {
    "anchor": [33, 8],
    "states": {
     "rest": [
      "................",
      "................",
      "................",
      "................",
      "...UDDDDDDDDU...",
      "......LLLL......",
      "................",
      "................",
      "................",
      "................"],
     "smile": [
      "................",
      "................",
      "................",
      "..D..........D..",
      "...DDDDDDDDDD...",
      "......LLLL......",
      "................",
      "................",
      "................",
      "................"],
     "frown": [
      "................",
      "................",
      "................",
      "................",
      ".....DDDDDD.....",
      "....D.HHHH.D....",
      "................",
      "................",
      "................",
      "................"],
     "laugh": [
      "................",
      "................",
      "..D..........D..",
      "...DttttttttD...",
      "...DmmmmmmmmD...",
      "....DmTTTTmD....",
      ".....DTTTTD.....",
      "......HHHH......",
      "................",
      "................"],
     "sing": [
      "................",
      "................",
      "......UUUU......",
      ".....DttttD.....",
      ".....DmmmmD.....",
      ".....DmTTmD.....",
      "......HHHH......",
      "................",
      "................",
      "................"],
     "shout": [
      "................",
      ".....DDDDDD.....",
      "....DttttttD....",
      "...DmmmmmmmmD...",
      "...DmmmmmmmmD...",
      "...DmmTTTTmmD...",
      "....DTTTTTTD....",
      ".....DHHHHD.....",
      "................",
      "................"],
     "M": [
      "................",
      "................",
      "................",
      "................",
      "...DDDDDDDDDD...",
      "................",
      "................",
      "................",
      "................",
      "................"],
     "F": [
      "................",
      "................",
      "................",
      "....UDDDDDDU....",
      "......tttt......",
      "......HHHH......",
      "................",
      "................",
      "................",
      "................"],
     "U": [
      "................",
      "................",
      "................",
      "......UDDU......",
      "......DmmD......",
      "......UHHU......",
      "................",
      "................",
      "................",
      "................"],
     "O": [
      "................",
      "................",
      "......UUUU......",
      ".....DmmmmD.....",
      ".....DmmmmD.....",
      ".....DmmmmD.....",
      "......HHHH......",
      "................",
      "................",
      "................"],
     "E": [
      "................",
      "................",
      "................",
      "...UDDDDDDDDU...",
      "...DttttttttD...",
      "....DmmmmmmD....",
      ".....HHHHHH.....",
      "................",
      "................",
      "................"],
     "A": [
      "................",
      "................",
      "................",
      ".....DDDDDD.....",
      "....DttttttD....",
      "....DmmmmmmD....",
      "....DmTTTTmD....",
      ".....DHHHHD.....",
      "................",
      "................"]
    }
   }
  },
  "C": {
   "label": "C: hybrid (paper likeness + sprite eyes)",
   "palette": {"sclera": "#eef3f2", "scleraShade": "#c3ccd4", "iris": "#33211d", "irisHi": "#6a4636", "white": "#f4fbff", "blush": "#f2ad98"},
   "static": [
    {
     "name": "nose",
     "anchor": [29, 14],
     "rows": [
      "rrrr",
      ".nn."]
    },
    {
     "name": "blushL",
     "anchor": [25, 2],
     "rows": [
      ".rrrrr.",
      "rrrrrrr",
      ".rrrrr."]
    },
    {
     "name": "blushR",
     "anchor": [25, 23],
     "rows": [
      ".rrrrr.",
      "rrrrrrr",
      ".rrrrr."]
    }],
   "brows": {
    "anchor": [9, 0],
    "states": {
     "neutral": [
      "................................",
      "................................",
      "................................",
      ".......................bbbb.....",
      "...Bbbbbbbbb........bbbB...bB...",
      ".........BBB........BBB.........",
      "................................"],
     "raised": [
      "................................",
      ".......................bbbb.....",
      "...Bbbbbbbbb........bbbB...bB...",
      ".........BBB........BBB.........",
      "................................",
      "................................",
      "................................"],
     "innerUp": [
      "................................",
      "................................",
      "........Bbbb........bbbB........",
      "....Bbbbb..............bbbbB....",
      "...bb......................bb...",
      "................................",
      "................................"],
     "furrowed": [
      "................................",
      "................................",
      "................................",
      "...bb......................bb...",
      ".....bbbb..............bbbb.....",
      ".........bbbb......bbbb.........",
      "................................"],
     "oneUp": [
      "................................",
      ".......................bbbb.....",
      "....................bbbB...bB...",
      "....................BBB.........",
      "...Bbbbbbbbb....................",
      ".........BBB....................",
      "................................"]
    }
   },
   "eyes": {
    "anchor": [16, 0],
    "mirror": true,
    "aperture": "we",
    "iris": {
     "normal": {
      "at": [2, 4],
      "glint": [1, 1],
      "rows": [
       "IIIII",
       "IpppI",
       "IpppI",
       "IIIII",
       "IiiiI",
       ".iii."]
     },
     "small": {
      "at": [2, 4],
      "glint": [1, 1],
      "rows": [
       "IIIII",
       "IpppI",
       "IpppI",
       "IiiiI",
       ".iii."]
     }
    },
    "look": {"dx": 2, "dy": 1},
    "blink": [[0.3, "half"], [0.75, "closed"]],
    "states": {
     "open": {
      "iris": "normal",
      "rows": [
       "............",
       "...kkkkkk...",
       ".kkkeeeeekk.",
       "kkewwwwwwwe.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "....wwwww...",
       "............",
       "............"]
     },
     "wide": {
      "iris": "small",
      "rows": [
       "...kkkkkk...",
       ".kkkwwwwwkk.",
       "kkwwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "....wwwww...",
       "............",
       "............"]
     },
     "smile": {
      "iris": "normal",
      "rows": [
       "............",
       "...kkkkkk...",
       ".kkkeeeeekk.",
       "kkewwwwwwwe.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...wwwwwww..",
       "............",
       "...rrrrr....",
       "..rrrrrrr..."]
     },
     "narrow": {
      "iris": "normal",
      "rows": [
       "............",
       "............",
       ".kkkkkkkkkk.",
       "kkeeeeeeeee.",
       "..wwwwwwwww.",
       "..wwwwwwwww.",
       "...nwwwwwn..",
       "............",
       "............",
       "............"]
     },
     "half": {
      "iris": "normal",
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "..kkkkkkkk..",
       "kkeeeeeeeee.",
       "...wwwwwww..",
       "....wwwww...",
       "............",
       "............"]
     },
     "closed": {
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "............",
       "............",
       ".kk......kk.",
       "..kkkkkkkk..",
       "............",
       "............"]
     },
     "soft": {
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "...nnnnnn...",
       "............",
       ".kk......kk.",
       "..kkkkkkkk..",
       "............",
       "............"]
     },
     "happy": {
      "rows": [
       "............",
       "............",
       "............",
       "............",
       "...kkkkkk...",
       ".kk......kk.",
       ".k........k.",
       "............",
       "...rrrrr....",
       "..rrrrrrr..."]
     }
    }
   },
   "mouth": {
    "anchor": [32, 8],
    "states": {
     "rest": [
      "................",
      "................",
      "................",
      "................",
      "....UDDDDDDU....",
      "......HHHH......",
      "................",
      "................",
      "................",
      "................"],
     "smile": [
      "................",
      "................",
      "................",
      "...D........D...",
      "....DDDDDDDD....",
      "......HHHH......",
      "................",
      "................",
      "................",
      "................"],
     "frown": [
      "................",
      "................",
      "................",
      "................",
      ".....DDDDDD.....",
      "....D.HHHH.D....",
      "................",
      "................",
      "................",
      "................"],
     "laugh": [
      "................",
      "................",
      "..D..........D..",
      "...DttttttttD...",
      "...DmmmmmmmmD...",
      "....DmTTTTmD....",
      ".....DTTTTD.....",
      "......HHHH......",
      "................",
      "................"],
     "sing": [
      "................",
      "................",
      "......UUUU......",
      ".....DttttD.....",
      ".....DmmmmD.....",
      ".....DmTTmD.....",
      "......HHHH......",
      "................",
      "................",
      "................"],
     "shout": [
      "................",
      ".....DDDDDD.....",
      "....DttttttD....",
      "...DmmmmmmmmD...",
      "...DmmmmmmmmD...",
      "...DmmTTTTmmD...",
      "....DTTTTTTD....",
      ".....DHHHHD.....",
      "................",
      "................"],
     "M": [
      "................",
      "................",
      "................",
      "................",
      "...DDDDDDDDDD...",
      "................",
      "................",
      "................",
      "................",
      "................"],
     "F": [
      "................",
      "................",
      "................",
      "....UDDDDDDU....",
      "......tttt......",
      "......HHHH......",
      "................",
      "................",
      "................",
      "................"],
     "U": [
      "................",
      "................",
      "................",
      "......UDDU......",
      "......DmmD......",
      "......UHHU......",
      "................",
      "................",
      "................",
      "................"],
     "O": [
      "................",
      "................",
      "......UUUU......",
      ".....DmmmmD.....",
      ".....DmmmmD.....",
      ".....DmmmmD.....",
      "......HHHH......",
      "................",
      "................",
      "................"],
     "E": [
      "................",
      "................",
      "................",
      "...UDDDDDDDDU...",
      "...DttttttttD...",
      "....DmmmmmmD....",
      ".....HHHHHH.....",
      "................",
      "................",
      "................"],
     "A": [
      "................",
      "................",
      "................",
      ".....DDDDDD.....",
      "....DttttttD....",
      "....DmmmmmmD....",
      "....DmTTTTmD....",
      ".....DHHHHD.....",
      "................",
      "................"]
    }
   }
  }
 },
 "emotes": {
  "neutral": {"brows": "neutral", "eyes": "open", "mouth": "rest"},
  "smile": {"brows": "neutral", "eyes": "smile", "mouth": "smile"},
  "sing_soft": {"brows": "innerUp", "eyes": "soft", "mouth": "sing"},
  "shout": {"brows": "furrowed", "eyes": "open", "mouth": "shout"},
  "laugh": {"brows": "raised", "eyes": "happy", "mouth": "laugh"},
  "determined": {"brows": "furrowed", "eyes": "narrow", "mouth": "frown"},
  "surprised": {"brows": "raised", "eyes": "wide", "mouth": "O"},
  "blink": {"brows": "neutral", "eyes": "closed", "mouth": "rest"}
 },
 "visemes": {"rest": "rest", "A": "A", "E": "E", "O": "O", "U": "U", "M": "M", "F": "F"},
 "shapeProposal": {
  "label": "fuller jaw, chin w 4.0 / h 2.6 / k 0.60",
  "chin": {"w": 4.0, "h": 2.6, "k": 0.6},
  "note": "Preview only. The r6 chin (w 3.2, h 2.0, k 0.68) is a straight taper that reads long and pointy next to the paper art and the PixelLab sprite; this keeps the heart shape and the chin width at the very bottom but fills the jaw between cheek and chin (about 2 voxels per side at mouth height)."
 }
}
