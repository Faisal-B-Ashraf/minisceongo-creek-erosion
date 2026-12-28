# Minisceongo Creek bank erosion

**A desktop study, built only from free public data, of how far the south bank of the "M" bend of Minisceongo Creek in West Haverstraw, New York moved between two public lidar flights: one for the U.S. Geological Survey in November 2011 and one for New York State in April 2022. It comes with an animated walk-through of every step and a project assistant: an open language model (Qwen or Llama) that runs on your own computer and answers questions only from the study notes.**

**[Open the walk-through and the assistant](https://faisal-b-ashraf.github.io/minisceongo-creek-erosion/)**

The question is whether the creek's south bank, the side with the houses, has moved toward the houses, and if so where, by how much and how fast. To answer it, the study lays a fixed ruler along the creek: a centreline with a station every 10 ft, 128 stations in all. At each station it cuts the ground across the creek twice, once in the 2011 USGS lidar and once in the 2022 New York State lidar, and measures how far the face of the south bank sits from the centreline in each. The difference is the movement. Every station also gets its own error limit, so that a small difference is not mistaken for erosion.

The answer is that the south bank stayed put along almost the whole bend: the measured movement is inside the error limit, which is typically 1.5 ft. One spot is actively eroding, at stations 72 to 75, where the creek leaves the dip between the two humps of the M. There the bank moved 2.6, 6.2 and 9.1 ft toward the houses at stations 72, 73 and 74, and 1.5 ft at station 75, which is only just over its error limit. At station 74 that is about 0.9 ft per year, averaged over the 10.4 years between the two flights.

> **Desktop study.** Everything here comes from public aerial photos and public lidar. It is not a substitute for a field inspection or a stamped engineering report, and it says nothing about what happened before 19 November 2011 or after 15 April 2022. The assistant can make mistakes: it lists the notes it used under each answer so that they can be checked.

<p align="center">
  <img src="readme/cross_section_station_74.png" width="49%" alt="Cross-section at station 74. The bank face in April 2022 sits 9.1 ft closer to the houses than in November 2011.">
  <img src="readme/map_south_bank.jpg" width="49%" alt="Map of the M bend on the 2025 New York State aerial photo. The south bank is white where it did not measurably move, red where it moved toward the houses and blue where it moved toward the creek.">
</p>

<p align="center"><sub>Left: the ground across the creek at station 74, from the two lidar datasets. Right: the south bank where it faces the creek. The gaps are where the bank stands back behind a gravel bar, out of the creek's reach at normal flows. The short red and blue marks away from the main spot are one or two stations each, which moved 1.4 to 3.0 ft, more than their error limit.</sub></p>

## The walk-through

[![Preview of the walk-through, one frame from each of the 10 steps](readme/walkthrough_preview.gif)](https://faisal-b-ashraf.github.io/minisceongo-creek-erosion/)

The [web page](https://faisal-b-ashraf.github.io/minisceongo-creek-erosion/) plays the whole study as an animation in 10 steps, with a plain-English caption for every scene. You can pause it, step back and forth, change the speed or watch it full screen. The preview above shows one frame from each step.

| Step | What happens |
|---|---|
| 1. The question | Is the south bank moving toward the houses? |
| 2. Line up the photos | State aerial photos from different years are slid so that each one sits on the 2025 photo, using things that do not move: curbs, driveways, roofs. |
| 3. Score and average | Every pixel is scored for how red-brown it is, and seven years are averaged. The creek shows up as one dark band. |
| 4. Draw the centreline | A cheapest-path search follows the dark band from one edge of the study area to the other. Smoothed, it becomes the centreline: a fixed ruler, the same for every year. |
| 5. Stations and cross lines | A station every 10 ft along the centreline (0 to 127), each with a cross line square to the creek. |
| 6. Lidar: two laser surveys | Only the ground points of the 2011 and 2022 lidar are kept. The 2011 points are slid 6.7 ft so that house roofs in the two datasets sit on top of each other. |
| 7. Ground surfaces | Each year's ground points become their own ground surface on a 1-ft grid. |
| 8. One cross-section | Both surfaces are cut along a cross line, and the bank face is measured at three heights. |
| 9. Every station | The same at all 128 stations, keeping only changes bigger than the error limit. |
| 10. The answer | One active erosion spot, at stations 72 to 75. |

The photos (steps 2 to 5) only build the ruler. Every number about bank movement (steps 6 to 9) comes from the lidar.

## What was found

![Bank movement at each station along the creek. Stations 72 to 75 stand out, up to 9.1 ft toward the houses. Most other bars are inside the grey error band.](readme/movement_by_station.png)

| Station | Bank moved toward the houses | Error limit | Average rate |
|---|---|---|---|
| 72 | 2.6 ft | 1.3 ft | 0.25 ft per year |
| 73 | 6.2 ft | 1.3 ft | 0.59 ft per year |
| 74 | 9.1 ft | 1.3 ft | 0.87 ft per year |
| 75 | 1.5 ft | 1.3 ft | 0.15 ft per year |

- **Most of the bank did not measurably move.** Of the 128 stations, 126 have a bank face that can be measured. At 91 of them the bank faces the creek, and at 80 of those 91 the movement is inside the station's error limit.
- **The erosion spot is on the outside of a bend.** At station 74 the foot of the bank moved more than the top (10.3 ft against 7.7 ft), the usual pattern when a bank is undercut and then slumps.
- **A few single stations are over their limit by a smaller amount.** Stations 36, 66 and 100 moved 1.5 to 2.0 ft toward the houses. Stations 38, 77, 79 and 80 moved 1.4 to 3.0 ft toward the creek.
- **Set-back banks are reported but not counted.** At 35 stations the high bank stands back behind a raised gravel bar or bench, more than 15 ft from the water's edge. Changes there, such as fill placed in a yard, are not creek erosion.
- **Rates are averages.** Banks usually fail in steps during floods, so the retreat may have happened in one or two events.

The full table, one row per station, is [`analysis/4_Results/LiDAR_South_Bank_Change.csv`](analysis/4_Results/LiDAR_South_Bank_Change.csv).

## How the error limit is set

Two lidar datasets flown 10 years apart never agree perfectly, even where nothing moved. Three checks, each made where the true change is known to be zero, measure how large that disagreement is:

- **Fewer points in 2011.** The 2011 lidar has about a quarter of the ground points of the 2022 lidar. The 2022 points were thinned to the 2011 density and the bank was measured again, 10 times at every station. In 95 of 100 tries the bank line moved less than 0.97 ft.
- **Lining up the two datasets.** As delivered, the 2011 lidar sits about 6.7 ft from the 2022 lidar. The shift was measured from the roofs of 29 house areas and checked on hillsides away from the creek. About 0.2 ft is left after the correction.
- **Height noise.** On ground away from the creek that did not change, the two ground surfaces differ in height by 0.2 ft on flat ground and up to 0.6 ft on steep ground.

These are combined into one limit per station at 95% confidence: 1.3 to 2.2 ft, depending on how steep the bank face is. A movement smaller than the limit is reported as no measurable change. The numbers behind the checks are in [`analysis/4_Results/LiDAR_Alignment_and_Accuracy.csv`](analysis/4_Results/LiDAR_Alignment_and_Accuracy.csv).

## The project assistant

The panel beside the animation is an open language model that answers questions about whatever is on screen, for example "Why use 40-ft squares?" or "What does the fit score measure?". The models are free to download and run on your own computer. No account or paid service is needed.

| Where the model runs | Open models offered | What it needs |
|---|---|---|
| On your computer, through [Ollama](https://ollama.com) (the default) | Qwen3.5 4B (recommended, 3.4 GB), Qwen3.5 9B (6.6 GB), Qwen3 8B (5.2 GB) | Ollama, a free, open-source program. On Windows the page offers a small setup file that installs and starts it. The page then downloads the model once. |
| Inside the browser | Qwen3.5 9B, 4B and 2B, Llama 3.1 8B, Llama 3.2 3B (1.0 to 4.7 GB) | Chrome or Edge, which run the model on the computer's graphics card (WebGPU) |
| On your own model server | Any model it serves | An OpenAI-compatible chat address, such as LM Studio or llama.cpp |

- **It answers only from the study notes.** The notes ([`docs/knowledge/knowledge_base.md`](docs/knowledge/knowledge_base.md)) are split into short passages. A keyword search picks the passages that best match the question and the current step, and only those are given to the language model. The passages used are listed under each answer.
- **Questions stay on your computer** with the first two choices.
- **It still works without a model.** The page then shows the best-matching notes instead of a written answer.
- **It also runs from the command line:** `python assistant/ask.py "Why use 40-ft squares?"`

## What is in the repository

| Path | What it holds |
|---|---|
| `docs/` | The web page served by GitHub Pages: the animation frames, the assistant, its notes and the setup file |
| `analysis/2_Scripts/` | The analysis, in Python. `01` fetches the state photos. `02` lines them up and builds the centreline and stations. `04` lines up the lidar, builds the ground surfaces, measures the bank and sets the error limits. `05` measures hand-traced bank lines, for a future photo comparison. |
| `analysis/3_GIS/` | The centreline, the 10-ft cross lines, the study area and the 2011 and 2022 south bank lines as shapefiles, and the ground-change raster |
| `analysis/4_Results/` | The per-station table, the section summary, the alignment and accuracy table, the photo offsets and three figures |
| `assistant/ask.py` | The assistant from the command line |
| `tools/` | Builders for the animation frames, the assistant's search index and the figures on this page |
| `serve_locally.*` | Opens the page on your own computer |

## Run it yourself

**Open the page on your own computer.** On Windows, double-click `serve_locally.bat`. Otherwise:

```bash
python serve_locally.py
```

**Repeat the analysis.** The photos and the lidar are public but too large to keep here, so the scripts fetch or read them:

```bash
pip install -r requirements.txt
python analysis/2_Scripts/01_fetch_imagery.py
python analysis/2_Scripts/04_lidar_south_bank.py <folder with the two .las files>
```

The two lidar tiles are downloaded by hand first; the links are in [`analysis/1_LiDAR/README.md`](analysis/1_LiDAR/README.md). The centreline and stations are already in `analysis/3_GIS`, so `02_align_and_transects.py` does not need to be run. If you do run it, it rebuilds them from the state photos alone. The published centreline also used one licensed 2026 aerial photo that is not in this repository; the difference is too small to see.

**Rebuild the page content** after a new run:

```bash
python tools/build_chunks.py            # the assistant's search index, with the per-station table
python tools/build_frames.py            # the animation frames
python tools/build_readme_figures.py    # the figures on this page
```

## Data

| Data | Owner and collection | Used for |
|---|---|---|
| Aerial photos, 2004 to 2025 | New York State Statewide Digital Orthoimagery Program, NYS ITS Geospatial Services ([orthos.its.ny.gov](https://orthos.its.ny.gov)) | Drawing the centreline, and visual checks |
| Lidar flown 19 November 2011 | U.S. Geological Survey Northeast lidar project, from the NYS GIS Clearinghouse ([gisdata.ny.gov](https://gisdata.ny.gov)), tile `18_05854562.las` | Every bank measurement |
| Lidar flown 15 April 2022 | New York State Southeast 4 County 2022 lidar project, from the NYS GIS Clearinghouse, tile `u_5850056150_2022.las` | Every bank measurement |

Both lidar datasets are raw classified point files. The 1-ft ground surfaces were built from them by the scripts here; they are not ready-made elevation models. Coordinates are NAD83 New York State Plane East in US survey feet (EPSG 2260). Elevations are NAVD88, in feet.

## Limits

- Lidar cannot see under water, so the creek bed and the underwater part of the bank were not measured.
- The 2011 lidar has about a quarter of the ground points of the 2022 lidar. That is included in the error limit, but it smooths small bank features.
- The result covers only 19 November 2011 to 15 April 2022.
- The centreline is a ruler built from photos. It is not a surveyed baseline and not the deepest line of the channel.
- The ground labels in the lidar files are taken as given. Thick brush on a bank could be counted as ground.
- The result should be checked in the field and against current surveys before any design.

Study and code by Faisal Ashraf, September 2026.
