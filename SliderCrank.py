import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider

# --- PARAMETERS (SI units: meters, kilograms, seconds) ---
mass_crank_init    = 0.6489   # kg
mass_rod_init      = 0.6489   # kg
mass_piston_init   = 0.3486   # kg
mass_cw_init       = 0.5      # kg (counterweight)

crank_radius_init      = 0.01524  # m (crank radius)
rod_length_init        = 0.1524   # m (connecting rod length)
cw_radius_init         = 0.02     # m (counterweight radius)

crank_com_offset_init  = 0.006    # m from axis to crank COM
rod_com_offset_init    = 0.08     # m from crank pin to rod COM
piston_com_offset_init = 0.02     # m from slider pin to piston COM
cw_com_offset_init     = 0.02     # m from counterweight pin to CW COM

rpm_init = 180  # RPM

# Time array
t = np.linspace(0, 2, 1000)

# Create figure and axes (compact chart)
fig = plt.figure(figsize=(7, 5))
ax = fig.add_axes([0.10, 0.45, 0.80, 0.45])  # [left, bottom, width, height]
ax.set_aspect('equal')
ax.grid(True)
ax.set_xlim(-0.2, 0.3)
ax.set_ylim(-0.2, 0.2)
ax.set_title('Slider-Crank with Counterweight Balancing')

# Plot elements
crank_line,     = ax.plot([], [], 'k-', linewidth=2, label='Crank')
rod_line,       = ax.plot([], [], 'c-', linewidth=2, label='Rod')
piston_line,    = ax.plot([], [], 'm-', linewidth=2, label='Piston')
cw_line,        = ax.plot([], [], 'y-', linewidth=2, label='Counterweight')
slider_path,    = ax.plot([], [], 'k:', linewidth=1, label='Slider Path')

# COM markers and path
crank_com_dot,  = ax.plot([], [], 'ro', label='Crank COM')
rod_com_dot,    = ax.plot([], [], 'bo', label='Rod COM')
piston_com_dot, = ax.plot([], [], 'go', label='Piston COM')
cw_com_dot,     = ax.plot([], [], 'yo', label='CW COM')
total_com_dot,  = ax.plot([], [], 'ks', label='Total COM')
total_com_path, = ax.plot([], [], 'k--', linewidth=1, alpha=0.5, label='Total COM Path')

# Initialize quiver placeholders for forces
f_crank_arrow  = ax.quiver([], [], [], [], color='r', angles='xy', scale_units='xy', scale=50, width=0.002)
f_rod_arrow    = ax.quiver([], [], [], [], color='b', angles='xy', scale_units='xy', scale=50, width=0.002)
f_piston_arrow = ax.quiver([], [], [], [], color='g', angles='xy', scale_units='xy', scale=50, width=0.002)
f_cw_arrow     = ax.quiver([], [], [], [], color='y', angles='xy', scale_units='xy', scale=50, width=0.002)
f_net_arrow    = ax.quiver([], [], [], [], color='purple', angles='xy', scale_units='xy', scale=50, width=0.002)

# Force text display
force_text = ax.text(0.02, 0.18, '', fontsize=10, family='monospace')

# Create slider panel
overlay_ax = fig.add_axes([0.10, 0.05, 0.80, 0.35])
overlay_ax.axis('off')

# Slider definitions
ax_mass_crank  = fig.add_axes([0.12, 0.21, 0.20, 0.03])
s_mass_crank   = Slider(ax_mass_crank, 'Mass Crank (kg)',  0.1, 2.0, valinit=mass_crank_init)
ax_mass_rod    = fig.add_axes([0.12, 0.17, 0.20, 0.03])
s_mass_rod     = Slider(ax_mass_rod,   'Mass Rod (kg)',    0.1, 2.0, valinit=mass_rod_init)
ax_mass_piston = fig.add_axes([0.12, 0.13, 0.20, 0.03])
s_mass_piston  = Slider(ax_mass_piston,'Mass Piston (kg)', 0.1, 2.0, valinit=mass_piston_init)
ax_mass_cw     = fig.add_axes([0.12, 0.09, 0.20, 0.03])
s_mass_cw      = Slider(ax_mass_cw,     'Mass CW (kg)',     0.0, 2.0, valinit=mass_cw_init)

ax_crank_rad = fig.add_axes([0.40, 0.21, 0.20, 0.03])
s_crank_rad    = Slider(ax_crank_rad,  'Crank Rad (m)',    0.005,0.05,valinit=crank_radius_init)
ax_rod_len = fig.add_axes([0.40, 0.17, 0.20, 0.03])
s_rod_len      = Slider(ax_rod_len,    'Rod Len (m)',      0.1,  0.3, valinit=rod_length_init)
ax_cw_rad = fig.add_axes([0.40, 0.13, 0.20, 0.03])
s_cw_rad       = Slider(ax_cw_rad,     'CW Rad (m)',       0.0,  0.05,valinit=cw_radius_init)

ax_crank_com   = fig.add_axes([0.7, 0.21, 0.20, 0.03])
s_crank_com    = Slider(ax_crank_com,  'Crank COM Off (m)',0.0,  0.02,valinit=crank_com_offset_init)
ax_rod_com     = fig.add_axes([0.7, 0.17, 0.20, 0.03])
s_rod_com      = Slider(ax_rod_com,    'Rod COM Off (m)',  0.0,  0.1, valinit=rod_com_offset_init)
ax_piston_com  = fig.add_axes([0.7, 0.13, 0.20, 0.03])
s_piston_com   = Slider(ax_piston_com, 'Piston COM Off (m)',0.0,0.05,valinit=piston_com_offset_init)
ax_cw_com      = fig.add_axes([0.7, 0.09, 0.20, 0.03])
s_cw_com       = Slider(ax_cw_com,     'CW COM Off (m)',   0.0,  0.05,valinit=cw_com_offset_init)
ax_rpm = fig.add_axes([0.12, 0.05, 0.20, 0.03])
s_rpm          = Slider(ax_rpm,        'Speed (RPM)',      90,   900,  valinit=rpm_init)

# Angle array
phi = np.zeros_like(t)

# Update function
def update_vars():
    global x_crank_pin, y_crank_pin, x_crank_com, y_crank_com
    global x_rod_com, y_rod_com, x_piston, x_piston_com
    global x_cw_pin, y_cw_pin, x_cw_com, y_cw_com
    global x_total_com, y_total_com
    global Fx_crank, Fy_crank, Fx_rod, Fy_rod, Fx_piston, Fy_piston, Fx_cw, Fy_cw, Fx_net, Fy_net
    global mag_crank, mag_rod, mag_piston, mag_cw, mag_net

    # Read slider values
    m_cr = s_mass_crank.val; m_ro = s_mass_rod.val
    m_pi = s_mass_piston.val; m_cw = s_mass_cw.val
    r    = s_crank_rad.val;    L    = s_rod_len.val
    r_cw = s_cw_rad.val
    d_cr = s_crank_com.val;     d_ro = s_rod_com.val
    d_pi = s_piston_com.val;    d_cw = s_cw_com.val
    omega = 2 * np.pi * s_rpm.val / 60

    # Kinematics
    phi[:] = omega * t
    x_crank_pin = r * np.cos(phi)
    y_crank_pin = r * np.sin(phi)
    x_piston = r * np.cos(phi) + np.sqrt(np.clip(L**2 - (r * np.sin(phi))**2, 0, None))
    x_cw_pin = r_cw * np.cos(phi + np.pi)
    y_cw_pin = r_cw * np.sin(phi + np.pi)

    # COM positions
    x_crank_com = d_cr * np.cos(phi)
    y_crank_com = d_cr * np.sin(phi)
    ux = (x_piston - x_crank_pin) / L
    uy = -y_crank_pin / L
    x_rod_com = x_crank_pin + d_ro * ux
    y_rod_com = y_crank_pin + d_ro * uy
    x_piston_com = x_piston + d_pi
    y_piston_com = np.zeros_like(t)
    x_cw_com = d_cw * np.cos(phi + np.pi)
    y_cw_com = d_cw * np.sin(phi + np.pi)

    # Total COM
    total_m = m_cr + m_ro + m_pi + m_cw
    x_total_com = (m_cr * x_crank_com + m_ro * x_rod_com + m_pi * x_piston_com + m_cw * x_cw_com) / total_m
    y_total_com = (m_cr * y_crank_com + m_ro * y_rod_com + m_pi * y_piston_com + m_cw * y_cw_com) / total_m

    # Accelerations
    ax_crank = -d_cr * omega**2 * np.cos(phi)
    ay_crank = -d_cr * omega**2 * np.sin(phi)
    ax_piston = np.gradient(np.gradient(x_piston, t), t)
    ay_piston = np.zeros_like(t)
    ax_rod = np.gradient(np.gradient(x_rod_com, t), t)
    ay_rod = np.gradient(np.gradient(y_rod_com, t), t)
    ax_cw = -d_cw * omega**2 * np.cos(phi + np.pi)
    ay_cw = -d_cw * omega**2 * np.sin(phi + np.pi)

    # Forces
    Fx_crank = m_cr * ax_crank
    Fy_crank = m_cr * ay_crank
    Fx_rod = m_ro * ax_rod
    Fy_rod = m_ro * ay_rod
    Fx_piston = m_pi * ax_piston
    Fy_piston = m_pi * ay_piston
    Fx_cw = m_cw * ax_cw
    Fy_cw = m_cw * ay_cw
    Fx_net = Fx_crank + Fx_rod + Fx_piston + Fx_cw
    Fy_net = Fy_crank + Fy_rod + Fy_piston + Fy_cw

    # Force magnitudes
    mag_crank = np.max(np.hypot(Fx_crank, Fy_crank))
    mag_rod = np.max(np.hypot(Fx_rod, Fy_rod))
    mag_piston = np.max(np.hypot(Fx_piston, Fy_piston))
    mag_cw = np.max(np.hypot(Fx_cw, Fy_cw))
    mag_net = np.max(np.hypot(Fx_net, Fy_net))

# Animation callback
def animate(i):
    global f_crank_arrow, f_rod_arrow, f_piston_arrow, f_cw_arrow, f_net_arrow

    # Update geometry lines
    crank_line.set_data([0, x_crank_pin[i]], [0, y_crank_pin[i]])
    rod_line.set_data([x_crank_pin[i], x_piston[i]], [y_crank_pin[i], 0])
    piston_line.set_data([x_piston[i], x_piston_com[i]], [0, 0])
    cw_line.set_data([0, x_cw_pin[i]], [0, y_cw_pin[i]])
    slider_path.set_data([0, x_piston[i]], [0, 0])

    # Update COM markers and path
    crank_com_dot.set_data([x_crank_com[i]], [y_crank_com[i]])
    rod_com_dot.set_data([x_rod_com[i]], [y_rod_com[i]])
    piston_com_dot.set_data([x_piston_com[i]], [0])
    cw_com_dot.set_data([x_cw_com[i]], [y_cw_com[i]])
    total_com_dot.set_data([x_total_com[i]], [y_total_com[i]])
    total_com_path.set_data(x_total_com[:i], y_total_com[:i])

    # Remove previous arrows
    for arr in (f_crank_arrow, f_rod_arrow, f_piston_arrow, f_cw_arrow, f_net_arrow):
        arr.remove()

    # Draw new force vectors
    f_crank_arrow = ax.quiver(x_crank_com[i], y_crank_com[i], Fx_crank[i], Fy_crank[i], color='r', angles='xy', scale_units='xy', scale=50, width=0.002)
    f_rod_arrow   = ax.quiver(x_rod_com[i],   y_rod_com[i],   Fx_rod[i],   Fy_rod[i],   color='b', angles='xy', scale_units='xy', scale=50, width=0.002)
    f_piston_arrow= ax.quiver(x_piston_com[i],0,              Fx_piston[i],Fy_piston[i],color='g', angles='xy', scale_units='xy', scale=50, width=0.002)
    f_cw_arrow    = ax.quiver(x_cw_com[i],    y_cw_com[i],    Fx_cw[i],    Fy_cw[i],    color='y', angles='xy', scale_units='xy', scale=50, width=0.002)
    f_net_arrow   = ax.quiver(x_total_com[i], y_total_com[i], Fx_net[i],   Fy_net[i],   color='purple', angles='xy', scale_units='xy', scale=50, width=0.002)

    # Update force text
    force_text.set_text(f"Fc:{mag_crank:5.1f} Fr:{mag_rod:5.1f} Fp:{mag_piston:5.1f} Fcw:{mag_cw:5.1f} Fnet:{mag_net:5.1f} N")

    return (
        crank_line, rod_line, piston_line, cw_line, slider_path,
        crank_com_dot, rod_com_dot, piston_com_dot, cw_com_dot, total_com_dot, total_com_path,
        f_crank_arrow, f_rod_arrow, f_piston_arrow, f_cw_arrow, f_net_arrow, force_text
    )

# Link sliders
for slider in [
    s_mass_crank, s_mass_rod, s_mass_piston, s_mass_cw,
    s_crank_rad, s_rod_len, s_cw_rad,
    s_crank_com, s_rod_com, s_piston_com, s_cw_com, s_rpm
]:
    slider.on_changed(lambda val: (update_vars(), plt.draw()))

# Run initialization and animation
update_vars()
ani = FuncAnimation(fig, animate, frames=len(t), interval=20, blit=False)
ax.legend()
plt.show()
