import matplotlib.pyplot as plt
import matplotlib.patches as patch
import json
import os
import time
import datetime;

path = os.getcwd()


def draw2(jsonInput):
    obj = json.loads(jsonInput)
    pieces = obj['puzzle']
    pilars = obj['pillars']
    plt.axes()

    rectangle = plt.Rectangle((0, 0), obj['length'], obj['width'], ec="yellow")
    plt.gca().add_patch(rectangle)
    for i in pieces:
        x1 = i[0]
        y1 = i[1]
        x2 = i[2]
        y2 = i[3]
        rectangle = plt.Rectangle((x1, y1), x2, y2, fc='blue', ec="red")
        plt.gca().add_patch(rectangle)
    for pilar in pilars:
      pillar = patch.Circle((pilar[0],pilar[1]),radius=1, color="limegreen")
      plt.gca().add_patch(pillar)

    plt.axis('scaled')
    plt.show()

