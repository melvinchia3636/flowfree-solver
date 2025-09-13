from flowfree_solver.solver import pyflow_solver_main
from flowfree_solver.cropboard import parse_from_image
from PIL import Image, ImageDraw
import os

LEFT = 1
RIGHT = 2
TOP = 4
BOTTOM = 8

DELTAS = [(LEFT, 0, -1),
          (RIGHT, 0, 1),
          (TOP, -1, 0),
          (BOTTOM, 1, 0)]

LR = LEFT | RIGHT
TB = TOP | BOTTOM
TL = TOP | LEFT
TR = TOP | RIGHT
BL = BOTTOM | LEFT
BR = BOTTOM | RIGHT

DIR_TYPES = [LR, TB, TL, TR, BL, BR]


def solve_flowfree(img_path):
    try:
        board_string, color_nodes = parse_from_image(img_path)
        print(board_string)
        path, colors = pyflow_solver_main(board_string)

        for row in range(len(path)):
            for col in range(len(path[row])):
                path[row][col] = ([i for i in colors.items() if i[1] ==
                                   path[row][col][0]][0][0], path[row][col][1])

        img = Image.new(
            'RGBA', (len(path[0]) * 50, len(path) * 50), (0, 0, 0, 255))

        overlay = Image.new(
            'RGBA', (len(path[0]) * 50, len(path) * 50), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        # draw the background
        draw.rectangle((0, 0, len(path[0]) * 50, len(path) * 50),
                       fill=(0, 0, 0, 255))

        # draw the grid
        for row in range(len(path)):
            draw.line([(0, row * 50), (len(path[0]) * 50, row * 50)],
                      fill=(100, 100, 100), width=1)
        for col in range(len(path[0])):
            draw.line([(col * 50, 0), (col * 50, len(path) * 50)],
                      fill=(100, 100, 100), width=1)

        for row in range(len(path)):
            for col in range(len(path[row])):
                color = color_nodes[path[row][col][0]]
                direction = path[row][col][1]

                # draw a subtle background rectangle
                draw.rectangle(
                    (col * 50 + 1, row * 50 + 1, col * 50 + 49, row * 50 + 49),
                    fill=(color[0], color[1], color[2], 50))

                if (direction == -1):
                    draw.circle(
                        (col * 50 + 25, row * 50 + 25), 18, fill=color)

                if (direction == TB):
                    # draw a vertical line
                    draw.line([(col * 50 + 25, row * 50),
                               (col * 50 + 25, row * 50 + 50)],
                              fill=color, width=16)

                elif (direction == LR):
                    # draw a horizontal line
                    draw.line([(col * 50, row * 50 + 25),
                               (col * 50 + 50, row * 50 + 25)],
                              fill=color, width=16)

                elif (direction == TL):
                    # draw an L shape
                    draw.line([(col * 50 + 25, row * 50),
                               (col * 50 + 25, row * 50 + 25)],
                              fill=color, width=16)
                    draw.line([(col * 50, row * 50 + 25),
                               (col * 50 + 33, row * 50 + 25)],
                              fill=color, width=16)

                elif (direction == TR):
                    # draw an L shape
                    draw.line([(col * 50 + 25, row * 50),
                               (col * 50 + 25, row * 50 + 25)],
                              fill=color, width=16)
                    draw.line([(col * 50 + 18, row * 50 + 25),
                               (col * 50 + 50, row * 50 + 25)],
                              fill=color, width=16)

                elif (direction == BL):
                    # draw an L shape
                    draw.line([(col * 50 + 26, row * 50 + 50),
                               (col * 50 + 26, row * 50 + 25)],
                              fill=color, width=16)
                    draw.line([(col * 50, row * 50 + 25),
                               (col * 50 + 33, row * 50 + 25)],
                              fill=color, width=16)

                elif (direction == BR):
                    # draw an L shape
                    draw.line([(col * 50 + 26, row * 50 + 50),
                               (col * 50 + 26, row * 50 + 18)],
                              fill=color, width=16)
                    draw.line([(col * 50 + 21, row * 50 + 25),
                               (col * 50 + 50, row * 50 + 25)],
                              fill=color, width=16)

        os.mkdir('output') if not os.path.exists('output') else None
        img = Image.alpha_composite(img, overlay)
        img.save(os.path.join('output', os.path.basename(img_path) + '.solved.png'))
    except Exception as e:
        raise e


for i in os.listdir('input'):
    if i.endswith('.jpg') or i.endswith('.png'):
        print(f"Processing {i}...")
        try:
            solve_flowfree(os.path.join('input', i))
            print(f"Finished processing {i}.")
        except Exception as e:
            print(f"Error processing {i}: {e}")
