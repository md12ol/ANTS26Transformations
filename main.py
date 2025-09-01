import itertools

import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.patches import Rectangle
from math import atan2
import numpy as np
from numpy.linalg import norm
from numpy.ma.core import shape
from matplotlib.axes._axes import Axes


# an object to hold the information contained within a triangle
class Triangle:
    def __init__(self, pos1, pos2, pos3, lbl1, lbl2, lbl3):
        self.positions = [pos1, pos2, pos3]
        self.labels = [lbl1, lbl2, lbl3]
        pass

    pass


def plot_robot(ax: Axes, position, size, color="black", label=None):
    ax.add_patch(Rectangle((position[0] - size / 2, position[1] - size / 2), size, size,
                           angle=0, facecolor=color, edgecolor='k'))
    ax.text(position[0], position[1] + size / 1.5, str(label), ha="center", va="bottom", fontsize=12, color="k")
    pass


def plot_stone(ax: Axes, position, size):
    ax.add_patch(Circle((position[0], position[1]), radius=size / 2,
                        angle=0, facecolor='pink', edgecolor='k'))
    pass


def plot_vector(ax: Axes, origin, x_axis, y_axis, vector, color='black'):
    vector_cam = vector[0] * x_axis + vector[1] * y_axis
    ax.quiver(origin[0], origin[1], vector_cam[0], vector_cam[1],
              angles='xy', scale_units='xy', scale=1, color=color)
    pass


def plot_line(ax: Axes, start, end, color='black'):
    vector = end - start
    ax.quiver(start[0], start[1], vector[0], vector[1], angles='xy', scale_units='xy', scale=1, color=color,
              headlength=0, headaxislength=0, headwidth=0)
    pass


def plot_triangle(ax: Axes, triangle: Triangle, color='black'):
    plot_line(ax, triangle.positions[0], triangle.positions[1], color=color)
    plot_line(ax, triangle.positions[1], triangle.positions[2], color=color)
    plot_line(ax, triangle.positions[0], triangle.positions[2], color=color)
    pass


def plot_reference_frame(ax: Axes, origin, x_unit_vec, y_unit_vec, scale=1.0):
    ax.quiver(origin[0], origin[1], x_unit_vec[0] * scale, x_unit_vec[1] * scale,
              angles='xy', scale_units='xy', scale=1)
    ax.quiver(origin[0], origin[1], y_unit_vec[0] * scale, y_unit_vec[1] * scale,
              angles='xy', scale_units='xy', scale=1)
    pass


def translation_matrix(x_shift, y_shift):
    return np.array([[1, 0, x_shift], [0, 1, y_shift], [0, 0, 1]])


def scale_matrix(scale):
    return np.array([[scale, 0, 0], [0, scale, 0], [0, 0, scale]])


def rotation_matrix(angle):
    return np.array([[np.cos(angle), -np.sin(angle), 0], [np.sin(angle), np.cos(angle), 0], [0, 0, 1]])


def math_for_finding_waldo():
    # let's set up a plot to visualize what we do
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_aspect('equal', adjustable='box')
    ax.set_xlim(-10, 300)
    ax.set_ylim(-10, 300)

    # plotting variables
    object_size = 10
    plot_axes_length = 25

    # set up the locations of the robots and waldo
    robotA_pos_cam = np.array([100, 50, 1])
    robotB_pos_cam = np.array([200, 150, 1])
    waldo_pos_cam = np.array([250, 120, 1])

    # add the robots to the plot
    plot_robot(ax, robotA_pos_cam, object_size, "orange")
    plot_robot(ax, robotB_pos_cam, object_size, "orange")
    plot_stone(ax, waldo_pos_cam, object_size)

    # just some variables for the camera reference frame needed for plotting
    cam_x_axis = np.array([1, 0, 1])
    cam_y_axis = np.array([0, 1, 1])
    cam_origin = np.array([0, 0, 0])

    # add the camera's reference frame
    plot_reference_frame(ax, cam_origin, cam_x_axis, cam_y_axis, plot_axes_length)

    # the reference frame F_AB is defined by the x-axis pointing from robotA to robotB: AB_axis
    AB_x_axis = robotB_pos_cam - robotA_pos_cam
    AB_y_axis = rotation_matrix(np.pi / 2) @ AB_x_axis  # rotate the x-axis pi/2 CCW
    plot_reference_frame(ax, robotA_pos_cam, AB_x_axis, AB_y_axis)

    # the reference frame F_A is defined by the axis pointing towards the robot's forward direction
    # we will assume this is towards (-1,0), but the robot will know this
    A_x_axis = np.array([-1, 0, 1])
    A_y_axis = rotation_matrix(np.pi / 2) @ A_x_axis
    plot_reference_frame(ax, robotA_pos_cam, A_x_axis, A_y_axis, plot_axes_length)

    # to determine the angle between the camera's x-axis and the AB-axis we use atan2(y, x)
    # important: this works because the camera's x-axis is the traditional x-axis (i.e., (1,0))
    AB_angle = atan2(AB_x_axis[1], AB_x_axis[0])
    print(f"Angle between x-axis and AB-axis: {AB_angle}")

    # we want to determine the location of waldo in terms of the AB reference frame
    # that is waldo_pos_AB = R @ S @ T @ waldo_pos_cam
    # where R is the rotation matrix, S is the scale matrix, and T is the translation matrix
    R = rotation_matrix(-AB_angle)  # negative because we are rotating the reference frame NOT the vector
    S = scale_matrix(1 / norm(robotB_pos_cam - robotA_pos_cam))
    T = translation_matrix(-robotA_pos_cam[0], -robotA_pos_cam[1])
    waldo_pos_AB = R @ S @ T @ waldo_pos_cam
    print(f"Waldo position in AB reference frame: {waldo_pos_AB}")

    # let's plot this vector to determine if the math was done properly
    plot_vector(ax, robotA_pos_cam, AB_x_axis, AB_y_axis, waldo_pos_AB, 'blue')

    # to determine the angle between AB's x-axis and the A's x-axis we use atan2(y, x)
    A_angle = atan2(A_x_axis[1], A_x_axis[0])
    print(f"Angle between x-axis and A's x-axis: {A_angle}")
    AB_to_A_angle = A_angle - AB_angle
    print(f"Angle between AB's x-axis and A's x-axis: {AB_to_A_angle}")

    # we want to determine the location of waldo in terms of the A reference frame
    # that is where waldo_pos_A = R @ S @ T @ waldo_pos_AB
    R = rotation_matrix(-AB_to_A_angle)  # negative because we are rotating the reference frame NOT the vector
    S = scale_matrix(norm(robotA_pos_cam - robotB_pos_cam))  # reverse the scaling done previously
    T = translation_matrix(0, 0)  # same origin
    waldo_pos_A = R @ S @ T @ waldo_pos_AB
    print(f"Waldo position in AB reference frame: {waldo_pos_A}")

    # let's plot the vector to determine if the math was done properly
    plot_vector(ax, robotA_pos_cam, A_x_axis, A_y_axis, waldo_pos_A, 'red')

    plt.show()
    pass


def calculate_angle_between_vectors(vector1, vector2):
    return np.degrees(np.arctan2(vector1[0] * vector2[1] - vector1[1] * vector2[0], np.dot(vector1, vector2)))


def make_nice(val):
    d = val % np.degrees((2 * np.pi))  # -> [0, 2π)
    return min(d, np.degrees(2 * np.pi - d))  # -> [0, π]


def close_angle(value, target, tolerance):
    return abs(value - target) < tolerance


# this method will determine the label assigned to one robot and the identities of the other robots for these angles
def determine_label(angles, topology):
    results = []
    for tri_idx, triangle in enumerate(topology):
        print(f"Looking at triangle with labels {triangle.labels}")
        # for each vertex
        for vertex in range(3):
            # create vectors from this vertex to the other two vertices in the triangle
            vec1 = triangle.positions[(vertex + 1) % 3] - triangle.positions[vertex]
            vec2 = triangle.positions[(vertex + 2) % 3] - triangle.positions[vertex]
            angle_between_vecs = make_nice(calculate_angle_between_vectors(vec1, vec2))

            for angle, robots in angles:
                if close_angle(angle, angle_between_vecs, 1):
                    results.append({'identity': robots[0], 'triangle': robots, 'tri_idx': tri_idx})
                    print(f"Vertex {triangle.labels[vertex]} is likely {robots[0]}")
                    pass
                pass
            pass
        pass
    return results


def math_for_labelling():
    # let's set up a plot to visualize what we do
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.set_aspect('equal', adjustable='box')
    ax.set_xlim(-10, 300)
    ax.set_ylim(-10, 300)

    # plotting variables
    object_size = 10
    plot_axes_length = 25

    # just some variables for the camera reference frame needed for plotting
    cam_x_axis = np.array([1, 0, 1])
    cam_y_axis = np.array([0, 1, 1])
    cam_origin = np.array([0, 0, 0])

    # add the camera's reference frame
    plot_reference_frame(ax, cam_origin, cam_x_axis, cam_y_axis, plot_axes_length)

    # set up the locations of the robots
    robotA_pos_cam = np.array([100, 50, 1])
    robotB_pos_cam = np.array([200, 175, 1])
    robotC_pos_cam = np.array([225, 50, 1])
    robotD_pos_cam = np.array([50, 250, 1])

    # add the robots to the plot
    plot_robot(ax, robotA_pos_cam, object_size, "pink", "0")
    plot_robot(ax, robotB_pos_cam, object_size, "pink", "1")
    plot_robot(ax, robotC_pos_cam, object_size, "pink", "2")
    plot_robot(ax, robotD_pos_cam, object_size, "pink", "3")

    # LOGIC: the roof cam node scans the picture and locates the positions of robots
    robot_positions_cam = [robotA_pos_cam, robotB_pos_cam, robotC_pos_cam, robotD_pos_cam]

    # LOGIC: the roof cam generates triangles for each set of three robots
    # enumerate(robot_positions_cam) -> pair each item with its index: (inx, itm)
    # then combinations(..., 3) -> generate all groups of three from enumerate(robot_positions_cam)
    robot_triangles = []
    for (i, a), (j, b), (k, c) in itertools.combinations(enumerate(robot_positions_cam), 3):
        robot_triangles.append(Triangle(a, b, c, i, j, k))
        pass

    identities_from_topology = set()
    for triangle in robot_triangles:
        for idx in range(3):
            pos = tuple(triangle.positions[idx])
            identities_from_topology.add((pos, triangle.labels[idx]))
            pass
        pass

    for pos, lbl in identities_from_topology:
        print(f"Robot at position {pos} has label {lbl}")
        pass

    # add the triangles to the plot
    colors = ['blue', 'green', 'red', 'cyan']  # for coloring
    for color, triangle in enumerate(robot_triangles):
        plot_triangle(ax, triangle, colors[color])
        pass

    # LOGIC: the triangles found are sent to each of the robots, this is the topology
    # let's continue with logic for a single robot, robot A in this case

    # the robot will first find the angle between its x-axis and all the robots it sees with its lidar
    # for that we need a frame of reference for robot A, we will borrow from above
    A_x_axis = np.array([-1, 0, 1])
    A_y_axis = rotation_matrix(np.pi / 2) @ A_x_axis
    plot_reference_frame(ax, robotA_pos_cam, A_x_axis, A_y_axis, plot_axes_length)

    # remember the logic on the robot will simply be able to find these angles using lidar but
    # to do this here we need some extra math, first lets get the vectors from robot A to the other robots
    # this is the same as the x-axis found in the previous method (so I will use the same naming convention)
    AB_x_axis = robotB_pos_cam - robotA_pos_cam
    AC_x_axis = robotC_pos_cam - robotA_pos_cam
    AD_x_axis = robotD_pos_cam - robotA_pos_cam

    # now find the angles
    AB_angle = calculate_angle_between_vectors(A_x_axis, AB_x_axis)
    AC_angle = calculate_angle_between_vectors(A_x_axis, AC_x_axis)
    AD_angle = calculate_angle_between_vectors(A_x_axis, AD_x_axis)
    print(f"Angle between A's x-axis and robot B: {AB_angle}")
    print(f"Angle between A's x-axis and robot C: {AC_angle}")
    print(f"Angle between A's x-axis and robot D: {AD_angle}")

    # let's go back to what will happen on the robot using lidar
    # it will get a list of angles of robots from its x-axis
    A_angles_to_x_axis = [(AB_angle, "1"), (AC_angle, "2"), (AD_angle, "3")]

    # it will then generate a list of angles between each pair of these angles
    # these will hopefully match with one from one of the triangles in the topology
    A_angles_between_robots = []
    for a, b in itertools.combinations(A_angles_to_x_axis, 2):
        # the make_nice(...) method ensures the angle returned is in range [0, pi], as we would expect for a triangle
        A_angles_between_robots.append([make_nice(b[0] - a[0]), ("0", a[1], b[1])])
        pass
    print(A_angles_between_robots)

    # now the robot knows all the angles between all pairs of robots it can see and a topology of the entire network
    # the following method takes these angles and the topology (robot_triangles) to determine the label for the robot
    results = determine_label(A_angles_between_robots, robot_triangles)
    print(results)

    # TODO: clean this code up and bit and make it more clear with better comments
    # TODO: have the robots identify who they can see

    plt.show()
    pass


def main():
    # math_for_finding_waldo()
    math_for_labelling()
    pass


if __name__ == '__main__':
    main()
    pass
