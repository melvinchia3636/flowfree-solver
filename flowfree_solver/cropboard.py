from PIL import Image, ImageEnhance


def darken_bright_pixels(img_gray, brightness_threshold):
    pixels = img_gray.load()
    width, height = img_gray.size

    for y in range(height):
        for x in range(width):
            if pixels[x, y] > brightness_threshold:
                pixels[x, y] = 0

    return img_gray


def enhance_contrast(img):
    img_gray = img.convert('L')
    darkened_img = darken_bright_pixels(img_gray, 200)
    enhanced_img = ImageEnhance.Color(darkened_img).enhance(0)
    enhanced_img = ImageEnhance.Brightness(enhanced_img).enhance(0.5)
    enhanced_img = ImageEnhance.Contrast(enhanced_img).enhance(10)
    enhanced_img = ImageEnhance.Sharpness(enhanced_img).enhance(2)
    enhanced_img = ImageEnhance.Brightness(enhanced_img).enhance(0.1)
    enhanced_img = ImageEnhance.Contrast(enhanced_img).enhance(10)
    enhanced_img = ImageEnhance.Brightness(enhanced_img).enhance(0.1)
    enhanced_img = ImageEnhance.Contrast(enhanced_img).enhance(20)
    enhanced_img = ImageEnhance.Brightness(enhanced_img).enhance(0.1)
    enhanced_img = ImageEnhance.Contrast(enhanced_img).enhance(20)
    return enhanced_img


def get_row_brightness_averages(img):
    img_gray = img.convert('L')
    pixels = img_gray.load()
    width, height = img_gray.size

    row_brightness = []
    for y in range(height):
        total_brightness = sum(pixels[x, y] for x in range(width))
        average_brightness = total_brightness // width
        row_brightness.append(average_brightness)

    return row_brightness


def get_column_brightness_averages(img):
    img_gray = img.convert('L')
    pixels = img_gray.load()
    width, height = img_gray.size

    column_brightness = []
    for x in range(width):
        total_brightness = sum(pixels[x, y] for y in range(height))
        average_brightness = total_brightness // height
        column_brightness.append(average_brightness)

    return column_brightness


def find_crop_boundaries(brightness_values):
    bright_indices = [
        i for i, brightness in enumerate(brightness_values)
        if brightness > 200
    ]

    if not bright_indices:
        return None

    return bright_indices[0], bright_indices[-1]


def get_color_distance(color1, color2=(0, 0, 0)):
    r, g, b = color1
    r2, g2, b2 = color2
    return ((r - r2) ** 2 + (g - g2) ** 2 + (b - b2) ** 2) ** 0.5


def get_average_color(colors):
    if not colors:
        return (0, 0, 0)
    r = sum(color[0] for color in colors) // len(colors)
    g = sum(color[1] for color in colors) // len(colors)
    b = sum(color[2] for color in colors) // len(colors)
    return (r, g, b)


def group_nodes_by_closest_color(nodes):
    color_groups = []
    for node in nodes:
        if node['position'] not in sum(color_groups, []):
            color_groups.append([node['position']])
        else:
            continue

        color_distances = {}
        for other_node in nodes:
            if other_node['position'] == node['position']:
                continue
            if other_node['position'] in sum(color_groups, []):
                continue
            color_distances[other_node['position']] = get_color_distance(
                node['color'], other_node['color'])

        try:
            closest_color = min(color_distances, key=color_distances.get)
            color_groups[-1].append(closest_color)
        except ValueError:
            continue

    alpha_gen = (i for i in "abcdefghijklmnopqrstuvwxyz")
    for i in range(len(color_groups)):
        color_groups[i] = {
            'name': next(alpha_gen),
            'color': get_average_color(
                [[i for i in nodes if i['position'] == pos][0]['color']
                 for pos in color_groups[i]]),
            'positions': color_groups[i]
        }

    return color_groups


def get_bounds(temp_cropped, row_brightness, column_brightness, crop_threshold=200):
    pixels = temp_cropped.load()
    width, height = temp_cropped.size

    row_index_to_detect = 0
    while (True):
        if (row_index_to_detect >= len(row_brightness) or
                row_brightness[row_index_to_detect] < crop_threshold):
            break
        row_index_to_detect += 1

    col_index_to_detect = 0
    while (True):
        if (col_index_to_detect >= len(column_brightness) or
                column_brightness[col_index_to_detect] < crop_threshold):
            break
        col_index_to_detect += 1

    target_rows = [pixels[i, row_index_to_detect] for i in range(width)]
    target_cols = [pixels[col_index_to_detect, i] for i in range(height)]

    print(target_rows)

    x_bounds = [[]]
    y_bounds = [[]]

    for i in range(len(target_rows)):
        if (target_rows[i] < 100):
            x_bounds[-1].append(i)
        elif x_bounds[-1]:
            x_bounds.append([])

    for i in range(len(target_cols)):
        if (target_cols[i] < 100):
            y_bounds[-1].append(i)
        elif y_bounds[-1]:
            y_bounds.append([])

    x_bounds = [(min(bound), max(bound))
                for bound in x_bounds if bound and max(bound) - min(bound) > 20]
    y_bounds = [(min(bound), max(bound))
                for bound in y_bounds if bound and max(bound) - min(bound) > 20]

    return y_bounds, x_bounds


def get_color_nodes(img, y_bounds, x_bounds):
    pixel = img.load()
    nodes = []

    for y_index in range(len(y_bounds)):
        y_start, y_end = y_bounds[y_index]
        for x_index in range(len(x_bounds)):
            x_start, x_end = x_bounds[x_index]
            center = pixel[(x_start + x_end) // 2, (y_start + y_end) // 2]

            if (get_color_distance(center) < 100):
                continue

            cropped = img.crop(
                (x_start, y_start, x_end + 1, y_end + 1))

            nodes.append({
                'color': center,
                'position': (y_index, x_index),
            })

    return nodes


def get_brightnesses(img_path):
    img = Image.open(img_path)
    enhanced_img = enhance_contrast(img)

    row_brightness = get_row_brightness_averages(enhanced_img)
    row_boundaries = find_crop_boundaries(row_brightness)

    first_row, last_row = row_boundaries

    orig_temp_cropped = img.crop(
        (0, first_row, img.width, last_row + 1))
    temp_cropped = enhanced_img.crop(
        (0, first_row, enhanced_img.width, last_row + 1))

    column_brightness = get_column_brightness_averages(temp_cropped)
    column_boundaries = find_crop_boundaries(column_brightness)

    first_col, last_col = column_boundaries

    orig_temp_cropped = orig_temp_cropped.crop(
        (first_col, 0, last_col + 1, orig_temp_cropped.height))
    temp_cropped = temp_cropped.crop(
        (first_col, 0, last_col + 1, temp_cropped.height))

    test = ImageEnhance.Brightness(temp_cropped).enhance(0.1)
    test = ImageEnhance.Contrast(test).enhance(10)
    test = ImageEnhance.Sharpness(test).enhance(0.1)
    test = ImageEnhance.Brightness(test).enhance(0.1)
    test = ImageEnhance.Contrast(test).enhance(10)
    test = ImageEnhance.Contrast(test).enhance(20)
    temp_cropped = test

    row_brightness = get_row_brightness_averages(temp_cropped)
    column_brightness = get_column_brightness_averages(temp_cropped)

    return orig_temp_cropped, temp_cropped, row_brightness, column_brightness


def construct_board_string(grouped_nodes, board_width, board_height):
    board_array = [['.' for _ in range(board_width)]
                   for _ in range(board_height)]
    for group in grouped_nodes:
        for pos in group['positions']:
            board_array[pos[0]][pos[1]] = group['name']

    board_string = '\n'.join(''.join(row) for row in board_array)
    return board_string


def parse_from_image(img_path):
    try:
        orig_temp_cropped, temp_cropped, row_brightnesses, col_brightnesses = get_brightnesses(
            img_path)
        y_bounds, x_bounds = get_bounds(
            temp_cropped, row_brightnesses, col_brightnesses)
        color_nodes = get_color_nodes(
            orig_temp_cropped, y_bounds, x_bounds)
        grouped_nodes = group_nodes_by_closest_color(color_nodes)
        board_string = construct_board_string(
            grouped_nodes, len(x_bounds), len(y_bounds))

        return board_string, {i['name']: i['color'] for i in grouped_nodes}
    except Exception as e:
        print(f"Error processing image: {e}")
        return None


if __name__ == "__main__":
    img_path = 'test.jpg'
    board_string, colors = parse_from_image(img_path)
    if board_string:
        print("Board String:")
        print(board_string)
        print("Colors:")
        for name, color in colors.items():
            print(f"{name}: {color}")
    else:
        print("Failed to parse the image.")
    print("Done.")
