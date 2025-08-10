# Counterweight Implementation in Dynamic Balancing Visualization

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider

# Units: inches for position, kilograms for mass, seconds for time
A = 1.0  # Amplitude of linear motion (inches)
r_init = 0.6  # Radius of rotating mass path (inches)
r_cw = 2.0  # Distance from origin for counterweight (inches)
rpm_init = 180
omega_init = 2 * np.pi * rpm_init / 60

mass1_init = 0.6489
mass2_init = 0.6489
mass3_init = 0.3486
mass_cw_init = 0.0  # Start with no counterweight

# Time
t = np.linspace(0, 2, 1000)

# Figure setup
fig = plt.figure(figsize=(12, 8))
ax = fig.add_axes([0.05, 0.35, 0.6, 0.6])
ax.set_aspect('equal')
ax.set_xlim(-2.5, 2.5)
ax.set_ylim(-2.5, 2.5)
ax.grid(True)
ax.set_title("Dynamic Balancing with Counterweight")

text_ax = fig.add_axes([0.7, 0.35, 0.25, 0.5])
text_ax.axis("off")
force_text = text_ax.text(0, 1, "", fontsize=12, verticalalignment='top', family='monospace')

# Plot elements
mass1_dot, = ax.plot([], [], 'ro', label='Mass 1 (X)')
mass2_dot, = ax.plot([], [], 'bo', label='Mass 2 (Y)')
mass3_dot, = ax.plot([], [], 'go', label='Mass 3 (Rotating)')
masscw_dot, = ax.plot([], [], 'mo', label='Counterweight')
com_dot, = ax.plot([], [], 'ko', label='Center of Mass')
trail, = ax.plot([], [], 'k--', linewidth=1, alpha=0.5)
f1_arrow = ax.quiver(0, 0, 0, 0, color='r', angles='xy', scale_units='xy', scale=500)
f2_arrow = ax.quiver(0, 0, 0, 0, color='b', angles='xy', scale_units='xy', scale=500)
f3_arrow = ax.quiver(0, 0, 0, 0, color='g', angles='xy', scale_units='xy', scale=500)
cw_arrow = ax.quiver(0, 0, 0, 0, color='m', angles='xy', scale_units='xy', scale=500)
net_force_arrow = ax.quiver(0, 0, 0, 0, color='purple', angles='xy', scale_units='xy', scale=500)

# Sliders
ax_mass1 = fig.add_axes([0.25, 0.25, 0.65, 0.03], facecolor='lightgoldenrodyellow')
ax_mass2 = fig.add_axes([0.25, 0.20, 0.65, 0.03], facecolor='lightgoldenrodyellow')
ax_mass3 = fig.add_axes([0.25, 0.15, 0.65, 0.03], facecolor='lightgoldenrodyellow')
ax_masscw = fig.add_axes([0.25, 0.10, 0.65, 0.03], facecolor='lightgoldenrodyellow')
ax_rpm = fig.add_axes([0.25, 0.05, 0.65, 0.03], facecolor='lightgoldenrodyellow')

s_mass1 = Slider(ax_mass1, 'Mass 1 (kg)', 0.1, 2.0, valinit=mass1_init)
s_mass2 = Slider(ax_mass2, 'Mass 2 (kg)', 0.1, 2.0, valinit=mass2_init)
s_mass3 = Slider(ax_mass3, 'Mass 3 (kg)', 0.1, 2.0, valinit=mass3_init)
s_masscw = Slider(ax_masscw, 'Mass CW (kg)', 0.0, 2.0, valinit=mass_cw_init)
s_rpm = Slider(ax_rpm, 'Speed (RPM)', 90, 900, valinit=rpm_init)

# Update variables

def update_variables():
    global x1, y1, x2, y2, x3, y3, xcw, ycw, x_com, y_com, omega
    global Fx1, Fy1, Fx2, Fy2, Fx3, Fy3, Fx_cw, Fy_cw, Fx_net, Fy_net
    global mag1, mag2, mag3, mag_cw, mag_net

    m1, m2, m3, mcw = s_mass1.val, s_mass2.val, s_mass3.val, s_masscw.val
    rpm = s_rpm.val
    omega = 2 * np.pi * rpm / 60

    total_mass = m1 + m2 + m3 + mcw

    x1 = A * np.cos(omega * t)
    y1 = np.zeros_like(t)
    x2 = np.zeros_like(t)
    y2 = A * np.cos(omega * t - np.pi/2)
    x3 = r_init * np.cos(omega * t)
    y3 = r_init * np.sin(omega * t)
    xcw = r_cw * np.cos(omega * t + np.pi)
    ycw = r_cw * np.sin(omega * t + np.pi)

    x_com = (m1*x1 + m2*x2 + m3*x3 + mcw*xcw) / total_mass
    y_com = (m1*y1 + m2*y2 + m3*y3 + mcw*ycw) / total_mass

    ax1 = -A * omega**2 * np.cos(omega * t)
    ay1 = np.zeros_like(t)
    ax2 = np.zeros_like(t)
    ay2 = -A * omega**2 * np.cos(omega * t - np.pi/2)
    ax3 = -r_init * omega**2 * np.cos(omega * t)
    ay3 = -r_init * omega**2 * np.sin(omega * t)
    axcw = -r_cw * omega**2 * np.cos(omega * t + np.pi)
    aycw = -r_cw * omega**2 * np.sin(omega * t + np.pi)

    Fx1 = m1 * ax1
    Fy1 = m1 * ay1
    Fx2 = m2 * ax2
    Fy2 = m2 * ay2
    Fx3 = m3 * ax3
    Fy3 = m3 * ay3
    Fx_cw = mcw * axcw
    Fy_cw = mcw * aycw

    Fx_net = Fx1 + Fx2 + Fx3 + Fx_cw
    Fy_net = Fy1 + Fy2 + Fy3 + Fy_cw

    mag1 = np.max(np.sqrt(Fx1**2 + Fy1**2))
    mag2 = np.max(np.sqrt(Fx2**2 + Fy2**2))
    mag3 = np.max(np.sqrt(Fx3**2 + Fy3**2))
    mag_cw = np.max(np.sqrt(Fx_cw**2 + Fy_cw**2))
    mag_net = np.max(np.sqrt(Fx_net**2 + Fy_net**2))

def animate(i):
    mass1_dot.set_data([x1[i]], [y1[i]])
    mass2_dot.set_data([x2[i]], [y2[i]])
    mass3_dot.set_data([x3[i]], [y3[i]])
    masscw_dot.set_data([xcw[i]], [ycw[i]])
    com_dot.set_data([x_com[i]], [y_com[i]])
    trail.set_data(x_com[:i+1], y_com[:i+1])

    global f1_arrow, f2_arrow, f3_arrow, cw_arrow, net_force_arrow
    for arrow in [f1_arrow, f2_arrow, f3_arrow, cw_arrow, net_force_arrow]:
        arrow.remove()

    f1_arrow = ax.quiver(x1[i], y1[i], Fx1[i], Fy1[i], color='r', angles='xy', scale_units='xy', scale=500)
    f2_arrow = ax.quiver(x2[i], y2[i], Fx2[i], Fy2[i], color='b', angles='xy', scale_units='xy', scale=500)
    f3_arrow = ax.quiver(x3[i], y3[i], Fx3[i], Fy3[i], color='g', angles='xy', scale_units='xy', scale=500)
    cw_arrow = ax.quiver(xcw[i], ycw[i], Fx_cw[i], Fy_cw[i], color='m', angles='xy', scale_units='xy', scale=500)
    net_force_arrow = ax.quiver(x_com[i], y_com[i], Fx_net[i], Fy_net[i], color='purple', angles='xy', scale_units='xy', scale=500)

    force_text.set_text(
        f"F₁ max = {mag1:5.2f} N\n"
        f"F₂ max = {mag2:5.2f} N\n"
        f"F₃ max = {mag3:5.2f} N\n"
        f"CW max = {mag_cw:5.2f} N\n"
        f"Net max = {mag_net:5.2f} N"
    )

    return mass1_dot, mass2_dot, mass3_dot, masscw_dot, com_dot, trail, force_text, \
           f1_arrow, f2_arrow, f3_arrow, cw_arrow, net_force_arrow

def update(val):
    update_variables()
    plt.draw()

s_mass1.on_changed(update)
s_mass2.on_changed(update)
s_mass3.on_changed(update)
s_masscw.on_changed(update)
s_rpm.on_changed(update)

update_variables()
ani = FuncAnimation(fig, animate, frames=len(t), interval=20, blit=False)
plt.legend()
plt.show()
