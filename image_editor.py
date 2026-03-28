#################################################################
# FILE : image_editor.py
# WRITER : your_name , your_login , your_id
# EXERCISE : intro2cs ex6 2024
# DESCRIPTION: A simple program that...
# STUDENTS I DISCUSSED THE EXERCISE WITH: Bugs Bunny, b_bunny.
#								 	      Daffy Duck, duck_daffy.
# WEB PAGES I USED: www.looneytunes.com/lola_bunny
# NOTES: ...
#################################################################

##############################################################################
#                                   Imports                                  #
##############################################################################
from math import floor
from ex6_helper import *
from typing import Optional

##############################################################################
#                                  Functions                                 #
##############################################################################


def separate_channels(image: ColoredImage) -> List[SingleChannelImage]:
    num_rows = len(image)
    num_cols = len(image[0])
    num_channels = len(image[0][0])

    SingleChannelList = [[[0 for _ in range(num_cols)] for _ in range(num_rows)] for _ in range(num_channels)]
    for row in range(num_rows):
        for column in range(num_cols):
            for channel in range(num_channels):
                SingleChannelList[channel][row][column] = image[row][column][channel]
    
    return SingleChannelList



def combine_channels(channels: List[SingleChannelImage]) -> ColoredImage:
    num_rows = len(channels[0])
    num_cols = len(channels[0][0])
    num_channels = len(channels)

    image = [[[0 for _ in range(num_channels)] for _ in range(num_cols)] for _ in range(num_rows)]
    for channel in range(num_channels):
        for row in range(num_rows):
            for column in range(num_cols):
                image[row][column][channel] = channels[channel][row][column]
    
    return image



def RGB2grayscale(colored_image: ColoredImage) -> SingleChannelImage:
    num_rows = len(colored_image)
    num_cols = len(colored_image[0])

    SingleChannelList = [[0 for _ in range(num_cols)] for _ in range(num_rows)]
    for row in range(num_rows):
        for column in range(num_cols):
            SingleChannelList[row][column] = round(colored_image[row][column][0]*0.299 + colored_image[row][column][1]*0.587 + colored_image[row][column][2]*0.114 )

    return SingleChannelList



def blur_kernel(size: int) -> Kernel:
    value = 1/(size*size)
    return [[value] * size for _ in range(size)]


def apply_kernel(image: SingleChannelImage, kernel: Kernel) -> SingleChannelImage:
    kernel_size = len(kernel)
    offset = kernel_size // 2
    new_image = [[0] * len(image[0]) for _ in range(len(image))]

    for i in range(len(image)):
        for j in range(len(image[0])):
            weighted_sum = 0
            for ki in range(kernel_size):
                for kj in range(kernel_size):
                    ni = i + ki - offset
                    nj = j + kj - offset
                    if ni < 0 or ni >= len(image) or nj < 0 or nj >= len(image[0]):
                        neighbor_value = image[i][j]
                    else:
                        neighbor_value = image[ni][nj]

                    weighted_sum += neighbor_value * kernel[ki][kj]

            new_pixel_value = round(weighted_sum)
            new_pixel_value = max(0, min(255, new_pixel_value))
            new_image[i][j] = new_pixel_value

    return new_image


def bilinear_interpolation(image: SingleChannelImage, y: float, x: float) -> int:
    x1, y1 = int(x), int(y)
    x2, y2 = int(x) + 1, int(y) + 1

    Q11 = image[y1][x1]
    Q21 = image[y1][x2] if x2 < len(image[0]) else Q11
    Q12 = image[y2][x1] if y2 < len(image) else Q11
    Q22 = image[y2][x2] if x2 < len(image[0]) and y2 < len(image) else Q11

    fxy1 = (x2 - x) * Q11 + (x - x1) * Q21
    fxy2 = (x2 - x) * Q12 + (x - x1) * Q22

    fxy = (y2 - y) * fxy1 + (y - y1) * fxy2

    return round(max(0, min(255, fxy)))
    


def resize(image: SingleChannelImage, new_height: int, new_width: int) -> SingleChannelImage:
    height_ratio = (len(image) - 1) / (new_height - 1) if new_height > 1 else 0
    width_ratio = (len(image[0]) - 1) / (new_width - 1) if new_width > 1 else 0

    new_image = [[0 for _ in range(new_width)] for _ in range(new_height)]

    for i in range(new_height):
        for j in range(new_width):
            original_y = i * height_ratio
            original_x = j * width_ratio
            if original_x.is_integer() and original_y.is_integer():
                new_image[i][j] = image[int(original_y)][int(original_x)]
            else:
                new_image[i][j] = bilinear_interpolation(image, original_y, original_x)

    return new_image


def rotate_90(image: Image, direction: str) -> Image:
    rotated_image = []

    if direction == 'R':
        for col in range(len(image[0])):
            new_row = [image[row][col] for row in reversed(range(len(image)))]
            rotated_image.append(new_row)

    elif direction == 'L':
        for col in reversed(range(len(image[0]))):
            new_row = [image[row][col] for row in range(len(image))]
            rotated_image.append(new_row)

    return rotated_image


def calculate_threshold(blurred_image: SingleChannelImage, block_size: int, c: float) -> SingleChannelImage:
    offset = block_size // 2
    threshold_image = [[0] * len(blurred_image[0]) for _ in range(len(blurred_image))]

    for i in range(len(blurred_image)):
        for j in range(len(blurred_image[0])):
            sum_values = 0
            count = 0
            for ki in range(-offset, offset + 1):
                for kj in range(-offset, offset + 1):
                    ni, nj = i + ki, j + kj
                    if 0 <= ni < len(blurred_image) and 0 <= nj < len(blurred_image[0]):
                        sum_values += blurred_image[ni][nj]
                    else:
                        sum_values += blurred_image[i][j]
                    count += 1
            threshold_value = (sum_values / count) - c
            threshold_image[i][j] = threshold_value

    return threshold_image

def detect_edges(image: SingleChannelImage, threshold_image: SingleChannelImage) -> SingleChannelImage:
    edges_image = [[0] * len(image[0]) for _ in range(len(image))]
    for i in range(len(image)):
        for j in range(len(image[0])):
            if image[i][j] < threshold_image[i][j]:
                edges_image[i][j] = 0
            else:
                edges_image[i][j] = 255
    return edges_image

def get_edges(image: SingleChannelImage, blur_size: int, block_size: int, c: float) -> SingleChannelImage:
    kernel = blur_kernel(blur_size)
    blurred_image = apply_kernel(image, kernel)
    threshold_image = calculate_threshold(blurred_image, block_size, c)
    edges_image = detect_edges(image, threshold_image)
    return edges_image

def quantize(image: SingleChannelImage, N: int) -> SingleChannelImage:
    quantized_image = [[0] * len(image[0]) for _ in range(len(image))]

    for i in range(len(image)):
        for j in range(len(image[0])):
            quantized_value = round(floor(image[i][j] * N / 256) * (255 / (N - 1)))
            quantized_image[i][j] = quantized_value

    return quantized_image


def quantize_colored_image(image: ColoredImage, N: int) -> ColoredImage:
    channels = separate_channels(image)
    quantized_channels = [quantize(channel, N) for channel in channels]
    return combine_channels(quantized_channels)


if __name__ == '__main__':
    pass
