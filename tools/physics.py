#!/usr/bin/env python3
"""Physics for the immersive-ui skill: turn world constants into colors and motion for web UIs.

Run `python3 tools/physics.py -h` for the commands. Every command prints plain text.
SI units throughout: m, s, kg, kelvin. Colors are sRGB hex.
"""
import argparse
import math
import re

G = 9.81


# ---------- color ----------

def hex_to_rgb(h):
	h = h.lstrip("#")
	return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def to_linear(c):
	return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def to_srgb(c):
	c = min(1.0, max(0.0, c))
	return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def lin(h):
	return tuple(to_linear(c) for c in hex_to_rgb(h))


def lin_to_hex(rgb):
	return "#" + "".join(f"{round(to_srgb(c) * 255):02X}" for c in rgb)


def clip_note(rgb):
	return "  (clipped: brighter than the display; lower --exposure or pick a darker surface)" if max(rgb) > 1.0 else ""


def oklch(h):
	r, g, b = lin(h)
	l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
	m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
	s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
	l, m, s = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
	L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
	a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
	b2 = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
	return L, math.hypot(a, b2), math.degrees(math.atan2(b2, a)) % 360


def planck_xy(T):
	"""Planckian locus, Kim et al. cubic spline, 1667 K to 25000 K."""
	if T <= 4000:
		x = -0.2661239e9 / T ** 3 - 0.2343589e6 / T ** 2 + 0.8776956e3 / T + 0.179910
	else:
		x = -3.0258469e9 / T ** 3 + 2.1070379e6 / T ** 2 + 0.2226347e3 / T + 0.240390
	if T <= 2222:
		y = -1.1063814 * x ** 3 - 1.34811020 * x ** 2 + 2.18555832 * x - 0.20219683
	elif T <= 4000:
		y = -0.9549476 * x ** 3 - 1.37418593 * x ** 2 + 2.09137015 * x - 0.16748867
	else:
		y = 3.0817580 * x ** 3 - 5.87338670 * x ** 2 + 3.75112997 * x - 0.37001483
	return x, y


def blackbody_linear(T):
	"""Linear sRGB of a blackbody at T, scaled so the largest channel is 1."""
	x, y = planck_xy(max(1667, min(25000, T)))
	X, Y, Z = x / y, 1.0, (1 - x - y) / y
	r = 3.2406 * X - 1.5372 * Y - 0.4986 * Z
	g = -0.9689 * X + 1.8758 * Y + 0.0415 * Z
	b = 0.0557 * X - 0.2040 * Y + 1.0570 * Z
	rgb = [max(0.0, c) for c in (r, g, b)]
	top = max(rgb)
	return tuple(c / top for c in rgb)


BRADFORD = ((0.8951, 0.2664, -0.1614), (-0.7502, 1.7135, 0.0367), (0.0389, -0.0685, 1.0296))


def _mul(m, v):
	return tuple(sum(a * b for a, b in zip(row, v)) for row in m)


def _xyz(rgb):
	return _mul(((0.4124, 0.3576, 0.1805), (0.2126, 0.7152, 0.0722), (0.0193, 0.1192, 0.9505)), rgb)


def _rgb(xyz):
	return _mul(((3.2406, -1.5372, -0.4986), (-0.9689, 1.8758, 0.0415), (0.0557, -0.2040, 1.0570)), xyz)


def white_balance(rgb, white_kelvin):
	"""Bradford adaptation: show rgb as an eye adapted to a blackbody at white_kelvin sees it on a D65 display."""
	src = _mul(BRADFORD, _xyz(blackbody_linear(white_kelvin)))
	dst = _mul(BRADFORD, _xyz((1.0, 1.0, 1.0)))
	sy = _xyz(blackbody_linear(white_kelvin))[1]
	src = tuple(c / sy for c in src)
	lms = _mul(BRADFORD, _xyz(rgb))
	adapted = tuple(c * d / s for c, d, s in zip(lms, dst, src))
	inv = ((0.9869929, -0.1470543, 0.1599627), (0.4323053, 0.5183603, 0.0492912), (-0.0085287, 0.0400428, 0.9684867))
	out = _rgb(_mul(inv, adapted))
	return tuple(max(0.0, c) for c in out)


def cct(h):
	r, g, b = lin(h)
	X = 0.4124 * r + 0.3576 * g + 0.1805 * b
	Y = 0.2126 * r + 0.7152 * g + 0.0722 * b
	Z = 0.0193 * r + 0.1192 * g + 0.9505 * b
	s = X + Y + Z
	x, y = X / s, Y / s

	def uv(x, y):
		d = -2 * x + 12 * y + 3
		return 4 * x / d, 6 * y / d

	u, v = uv(x, y)
	best = min(range(1667, 25001, 5), key=lambda T: sum((p - q) ** 2 for p, q in zip(uv(*planck_xy(T)), (u, v))))
	pu, pv = uv(*planck_xy(best))
	return best, math.copysign(math.hypot(u - pu, v - pv), v - pv)


def koschmieder(obj, bg, sigma, d):
	"""Object seen through d metres of a medium with extinction sigma (per channel, 1/m), linear RGB."""
	return tuple(o * math.exp(-s * d) + b * (1 - math.exp(-s * d)) for o, b, s in zip(obj, bg, sigma))


def transmit(light, sigma, d):
	return tuple(c * math.exp(-s * d) for c, s in zip(light, sigma))


def apca(text, bg):
	def Y(h):
		r, g, b = hex_to_rgb(h)
		y = 0.2126729 * r ** 2.4 + 0.7151522 * g ** 2.4 + 0.0721750 * b ** 2.4
		return y + (0.022 - y) ** 1.414 if y < 0.022 else y

	yt, yb = Y(text), Y(bg)
	if yb > yt:
		s = (yb ** 0.56 - yt ** 0.57) * 1.14
		return 0.0 if s < 0.1 else (s - 0.027) * 100
	s = (yb ** 0.65 - yt ** 0.62) * 1.14
	return 0.0 if s > -0.1 else (s + 0.027) * 100


RAYLEIGH_SEA_LEVEL = (5.8e-6, 13.5e-6, 33.1e-6)  # 1/m at 680, 550, 440 nm
AIR_SCALE_HEIGHT = 8000.0  # m
HAZE_SCALE_HEIGHT = 1200.0  # m
EARTH_RADIUS = 6371000.0
STEVENS_EXPONENT = 1 / 3  # perceived brightness grows as luminance to the power 0.33
NOON_LUX = 100000.0


def airmass(elevation_deg):
	h = max(elevation_deg, -0.5)
	return 1 / (math.sin(math.radians(h)) + 0.50572 * (h + 6.07995) ** -1.6364)


def sun_linear(elevation_deg, altitude_m=0.0, T=5772, haze_sigma=0.0):
	"""Direct sunlight after the atmosphere. haze_sigma is grey Mie extinction at the ground, 3.912 / visibility."""
	density = math.exp(-altitude_m / AIR_SCALE_HEIGHT)
	m = airmass(elevation_deg)
	tau = [(b * AIR_SCALE_HEIGHT * density + haze_sigma * HAZE_SCALE_HEIGHT) * m for b in RAYLEIGH_SEA_LEVEL]
	return tuple(c * math.exp(-t) for c, t in zip(blackbody_linear(T), tau))


def sigma_air(altitude_m=0.0, visibility_km=0.0):
	"""Extinction of air per metre at an altitude. Haze is grey Mie extinction from the local visibility."""
	haze = 3.912 / (visibility_km * 1000) if visibility_km else 0.0
	return tuple(b * math.exp(-altitude_m / AIR_SCALE_HEIGHT) + haze for b in RAYLEIGH_SEA_LEVEL)


def sky_linear(view_elev, sun_elev, azimuth_diff=180.0, altitude_m=0.0, haze_sigma=0.0, T=5772, steps=200):
	"""Single-scattering sky radiance, relative to a white matte surface facing a sun of irradiance 1."""
	e, s = math.radians(view_elev), math.radians(sun_elev)
	cos_t = math.sin(e) * math.sin(s) + math.cos(e) * math.cos(s) * math.cos(math.radians(azimuth_diff))
	phase_r = 3 / (16 * math.pi) * (1 + cos_t * cos_t)
	gm = 0.76
	phase_m = (1 - gm * gm) / (4 * math.pi * (1 + gm * gm - 2 * gm * cos_t) ** 1.5)
	r0 = EARTH_RADIUS + altitude_m
	top = EARTH_RADIUS + 60000.0
	b = r0 * math.sin(e)

	def hits(r):
		disc = b * b - (r0 * r0 - r * r)
		return None if disc < 0 else (-b - math.sqrt(disc), -b + math.sqrt(disc))

	shell = hits(top)
	if shell is None or shell[1] <= 0:
		return (0.0, 0.0, 0.0)
	start = max(0.0, shell[0])
	end = shell[1]
	ground = hits(EARTH_RADIUS)
	if ground and ground[0] > start:
		end = min(end, ground[0])
	ds = (end - start) / steps
	sun = blackbody_linear(T)
	m_sun = airmass(sun_elev)
	depth_r = depth_m = 0.0
	out = [0.0, 0.0, 0.0]
	for i in range(steps):
		d = start + (i + 0.5) * ds
		h = max(0.0, math.sqrt(r0 * r0 + d * d + 2 * r0 * d * math.sin(e)) - EARTH_RADIUS)
		dr, dm = math.exp(-h / AIR_SCALE_HEIGHT), math.exp(-h / HAZE_SCALE_HEIGHT)
		depth_r += dr * ds
		depth_m += dm * ds
		for c in range(3):
			br = RAYLEIGH_SEA_LEVEL[c]
			t_view = math.exp(-(br * depth_r + haze_sigma * depth_m))
			t_sun = math.exp(-(br * AIR_SCALE_HEIGHT * dr + haze_sigma * HAZE_SCALE_HEIGHT * dm) * m_sun)
			out[c] += sun[c] * t_sun * (br * dr * phase_r + haze_sigma * dm * phase_m) * t_view * ds
	return tuple(c * math.pi for c in out)


def exposure_for(lux):
	return (lux / NOON_LUX) ** STEVENS_EXPONENT


def sun_elevation(lat_deg, day_of_year, solar_hour):
	decl = math.radians(-23.44) * math.cos(2 * math.pi * (day_of_year + 10) / 365)
	h = math.radians(15 * (solar_hour - 12))
	lat = math.radians(lat_deg)
	return math.degrees(math.asin(math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(h)))


def fresnel(theta_deg, n1=1.0, n2=1.333):
	ti = math.radians(theta_deg)
	st = n1 / n2 * math.sin(ti)
	if st >= 1:
		return 1.0
	tt = math.asin(st)
	rs = ((n1 * math.cos(ti) - n2 * math.cos(tt)) / (n1 * math.cos(ti) + n2 * math.cos(tt))) ** 2
	rp = ((n1 * math.cos(tt) - n2 * math.cos(ti)) / (n1 * math.cos(tt) + n2 * math.cos(ti))) ** 2
	return (rs + rp) / 2


# ---------- motion ----------

def fall_params(mass, rho_body, rho_fluid, cd, area, ca=0.5):
	"""Body released from rest in a fluid. Returns (v_terminal, g_effective, tau). rho_fluid = 0 means vacuum."""
	volume = mass / rho_body
	weight = (mass - rho_fluid * volume) * G
	g_eff = weight / (mass + ca * rho_fluid * volume)
	if rho_fluid == 0 or cd == 0:
		return math.inf, g_eff, math.inf
	vt = math.copysign(math.sqrt(abs(2 * weight / (rho_fluid * cd * area))), weight)
	return vt, g_eff, abs(vt / g_eff)


def fall_distance(t, vt, g_eff):
	if math.isinf(vt):
		return 0.5 * g_eff * t * t
	return vt * vt / abs(g_eff) * math.log(math.cosh(abs(g_eff) * t / abs(vt)))


def fall_time(distance, vt, g_eff):
	lo, hi = 0.0, 1.0
	while fall_distance(hi, vt, g_eff) < distance:
		hi *= 2
	for _ in range(80):
		mid = (lo + hi) / 2
		lo, hi = (mid, hi) if fall_distance(mid, vt, g_eff) < distance else (lo, mid)
	return hi


def coast_distance(t, v0, tau=None, drag_length=None):
	"""Coasting body. Linear drag: tau = m / b. Quadratic drag: drag_length = 2 m / (rho Cd A)."""
	if tau is not None:
		return v0 * tau * (1 - math.exp(-t / tau))
	return drag_length * math.log(1 + v0 * t / drag_length)


def spring_position(t, zeta, period):
	"""Unit step response of a damped spring. period is the undamped natural period."""
	w0 = 2 * math.pi / period
	if zeta < 1:
		wd = w0 * math.sqrt(1 - zeta * zeta)
		return 1 - math.exp(-zeta * w0 * t) * (math.cos(wd * t) + zeta * w0 / wd * math.sin(wd * t))
	if zeta == 1:
		return 1 - math.exp(-w0 * t) * (1 + w0 * t)
	s1 = -w0 * (zeta - math.sqrt(zeta * zeta - 1))
	s2 = -w0 * (zeta + math.sqrt(zeta * zeta - 1))
	return 1 + (s2 * math.exp(s1 * t) - s1 * math.exp(s2 * t)) / (s1 - s2)


def spring_settle(zeta, period, tol=0.02):
	t, dt, last_out = 0.0, period / 2000, 0.0
	while t < period * 200:
		if abs(spring_position(t, zeta, period) - 1) > tol:
			last_out = t
		t += dt
	return last_out


def deep_wave_period(wavelength):
	return math.sqrt(2 * math.pi * wavelength / G)


def wave_period(wavelength, depth=math.inf, g=G):
	k = 2 * math.pi / wavelength
	w = math.sqrt(g * k * (1 if math.isinf(depth) else math.tanh(k * depth)))
	return 2 * math.pi / w


def roll_period(beam, gm, c=0.4):
	return 2 * c * beam / math.sqrt(gm)


def heave_period(draft, ca=0.2, g=G):
	return 2 * math.pi * math.sqrt((1 + ca) * draft / g)


def pendulum_period(length, g=G):
	return 2 * math.pi * math.sqrt(length / g)


def min_jerk(u):
	return 10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5


def over_srgb(top, alpha, bg):
	return "#" + "".join(f"{round((a * alpha + b * (1 - alpha)) * 255):02X}" for a, b in zip(hex_to_rgb(top), hex_to_rgb(bg)))


def css_linear(fn, duration, tolerance=0.005, end=None):
	"""CSS linear() easing that samples fn over [0, duration], with enough points for the tolerance. Returns (css, max_error)."""
	start = fn(0.0)
	end = fn(duration) if end is None else end
	at = lambda u: (fn(duration * u) - start) / (end - start)
	points = 16
	while True:
		ys = [at(i / points) for i in range(points + 1)]
		err = max(abs(at((i + j / 8) / points) - (ys[i] + (ys[i + 1] - ys[i]) * j / 8)) for i in range(points) for j in range(1, 8))
		if err <= tolerance or points >= 8192:
			return "linear(" + ", ".join(f"{y:.4f}" for y in ys) + ")", err
		points *= 2


# ---------- CLI ----------

def main():
	p = argparse.ArgumentParser(description=__doc__)
	sub = p.add_subparsers(dest="cmd", required=True)

	a = sub.add_parser("blackbody", help="hex of a blackbody light, optionally under a white balance")
	a.add_argument("kelvin", type=float, nargs="+")
	a.add_argument("--white", type=float, help="kelvin of the scene's dominant light; the eye adapts to it")

	a = sub.add_parser("cct", help="nearest blackbody temperature and Duv of a hex")
	a.add_argument("hex", nargs="+")

	a = sub.add_parser("oklch", help="OKLCH of hex colors")
	a.add_argument("hex", nargs="+")

	a = sub.add_parser("ramp", help="ground ramp: lit surfaces seen through a medium at given distances")
	a.add_argument("--light", required=True, help="hex of the light on the surface: a blackbody, sun, or sky output, already white-balanced")
	a.add_argument("--albedo", default="#FFFFFF", help="hex of the surface's reflectance; multiplies the light")
	a.add_argument("--distances", type=float, nargs="*", help="metres of each step; overrides --start/--step/--steps")
	a.add_argument("--inverse-square", type=float, metavar="REF", help="the light is a lamp REF metres from the first step; dims as (REF/r)^2")
	a.add_argument("--incidence", type=float, help="degrees between the light and the surface; multiplies the light by sin(angle). For level ground in sunlight, the sun's elevation")
	a.add_argument("--background", default="#000000", help="hex the medium fades to (in-scattered light)")
	a.add_argument("--sigma", type=float, nargs=3, default=[0.0, 0.0, 0.0], help="extinction per metre for R G B (see the sigma command)")
	a.add_argument("--step", type=float, default=1.0, help="metres per step")
	a.add_argument("--start", type=float, default=0.0, help="distance of the first step in metres")
	a.add_argument("--steps", type=int, default=5)
	a.add_argument("--exposure", type=float, default=1.0, help="multiplies linear light, for night scenes")

	a = sub.add_parser("sun", help="direct sunlight color by elevation and altitude")
	a.add_argument("--elevation", type=float, nargs="+", required=True)
	a.add_argument("--altitude", type=float, default=0.0)
	a.add_argument("--visibility", type=float, default=0.0, help="km; 0 means no haze")
	a.add_argument("--kelvin", type=float, default=5772, help="source temperature; the moon is about 4100")
	a.add_argument("--white", type=float, help="kelvin the eye is adapted to")
	a.add_argument("--exposure", type=float, default=1.0, help="from the exposure command")

	a = sub.add_parser("sun-elevation", help="sun elevation in degrees")
	a.add_argument("--lat", type=float, required=True)
	a.add_argument("--day", type=int, required=True, help="day of year")
	a.add_argument("--hour", type=float, nargs="+", required=True, help="local solar hour")

	a = sub.add_parser("fresnel", help="reflectance of a surface by viewing angle from the normal")
	a.add_argument("--n", type=float, default=1.333)
	a.add_argument("--angle", type=float, nargs="+", required=True)

	a = sub.add_parser("apca", help="APCA Lc of text on backgrounds")
	a.add_argument("--text", required=True)
	a.add_argument("--bg", nargs="+", required=True)
	a.add_argument("--alpha", type=float, default=1.0, help="text opacity; the text is blended over each background in sRGB, as CSS does")

	a = sub.add_parser("fall", help="release from rest in a fluid; prints tau, v_t, time to fall, CSS easing")
	a.add_argument("--mass", type=float, required=True)
	a.add_argument("--rho-body", type=float, required=True)
	a.add_argument("--rho-fluid", type=float, required=True, help="0 for vacuum")
	a.add_argument("--cd", type=float, default=1.0)
	a.add_argument("--area", type=float, default=1.0)
	a.add_argument("--ca", type=float, default=0.5)
	a.add_argument("--distance", type=float, required=True, help="metres the body travels on screen")
	a.add_argument("--g", type=float, default=G)

	a = sub.add_parser("coast", help="coast to rest after a push; prints the stop time and CSS easing")
	a.add_argument("--v0", type=float, required=True)
	a.add_argument("--tau", type=float, help="linear drag time constant m / b")
	a.add_argument("--drag-length", type=float, help="quadratic drag length 2 m / (rho Cd A)")
	a.add_argument("--mass", type=float, help="with --rho, --cd, --area: computes the drag length")
	a.add_argument("--rho", type=float, help="fluid density")
	a.add_argument("--cd", type=float, default=1.0)
	a.add_argument("--area", type=float)
	a.add_argument("--distance", type=float, help="also print the time to travel this far")
	a.add_argument("--until", type=float, default=0.02, help="stop when speed falls to this fraction of v0")

	a = sub.add_parser("spring", help="damped spring; prints settle time and CSS easing")
	a.add_argument("--zeta", type=float, help="damping ratio")
	a.add_argument("--period", type=float, help="undamped natural period in seconds")
	a.add_argument("--mass", type=float, help="with --stiffness (N/m) and --damping (N s/m): computes zeta and period")
	a.add_argument("--stiffness", type=float)
	a.add_argument("--damping", type=float)

	a = sub.add_parser("periods", help="natural periods")
	a.add_argument("--wavelength", type=float, nargs="*", default=[])
	a.add_argument("--depth", type=float, default=math.inf)
	a.add_argument("--pendulum", type=float, nargs="*", default=[])
	a.add_argument("--roll", type=float, nargs=2, metavar=("BEAM", "GM"))
	a.add_argument("--heave", type=float, nargs="*", default=[], help="draft in metres")
	a.add_argument("--drift", type=float, nargs=2, metavar=("WIDTH_M", "SPEED"), help="time to cross WIDTH_M at SPEED m/s")
	a.add_argument("--g", type=float, default=G)

	a = sub.add_parser("scale", help="px per metre and the screen acceleration of gravity")
	a.add_argument("--size-m", type=float, required=True)
	a.add_argument("--size-px", type=float, required=True)
	a.add_argument("--g", type=float, default=G)
	a.add_argument("--s", type=float, default=1.0, help="time scale")
	a.add_argument("--screen-px", type=float, help="screen width in px; prints its width in metres")
	a.add_argument("--m", type=float, nargs="*", default=[], help="lengths in metres to print in px")

	a = sub.add_parser("sigma", help="extinction per metre (R G B) of a medium")
	a.add_argument("--air", action="store_true")
	a.add_argument("--altitude", type=float, default=0.0)
	a.add_argument("--visibility", type=float, default=0.0, help="km")
	a.add_argument("--water", action="store_true", help="pure water absorption, Pope & Fry 1997")

	a = sub.add_parser("sky", help="sky color by view elevation (single scattering)")
	a.add_argument("--sun-elevation", type=float, required=True, help="degrees; for a moonlit sky give the moon")
	a.add_argument("--view", type=float, nargs="+", required=True, help="view elevations in degrees, 0 is the horizon")
	a.add_argument("--azimuth", type=float, default=180.0, help="degrees between view and sun; 180 looks away from the sun")
	a.add_argument("--altitude", type=float, default=0.0)
	a.add_argument("--visibility", type=float, default=0.0, help="km")
	a.add_argument("--kelvin", type=float, default=5772)
	a.add_argument("--white", type=float)
	a.add_argument("--exposure", type=float, default=1.0)

	a = sub.add_parser("exposure", help="display exposure for a scene illuminance (Stevens' power law)")
	a.add_argument("--lux", type=float, nargs="+", required=True)

	a = sub.add_parser("slide", help="slide to rest on friction (braking, a card on a desk); constant deceleration")
	a.add_argument("--v0", type=float, required=True)
	a.add_argument("--mu", type=float, required=True)
	a.add_argument("--g", type=float, default=G)

	a = sub.add_parser("reach", help="a move made by a person or the observer (minimum jerk)")
	a.add_argument("--distance", type=float, required=True, help="metres, or degrees for a turn")
	a.add_argument("--vpeak", type=float, required=True, help="peak speed in the same unit per second")

	a = sub.add_parser("parallax", help="screen speed of layers relative to the nearest layer")
	a.add_argument("--z", type=float, nargs="+", required=True, help="layer distances in metres, nearest first")
	a.add_argument("--period", type=float, help="seconds the nearest layer takes to cross the screen; prints each layer's")

	a = sub.add_parser("bounce", help="bounces after a drop")
	a.add_argument("--e", type=float, required=True, help="coefficient of restitution")
	a.add_argument("--height", type=float, required=True)
	a.add_argument("--g", type=float, default=G)

	a = sub.add_parser("over", help="CSS blend of a color at an opacity over backgrounds (sRGB)")
	a.add_argument("--top", required=True)
	a.add_argument("--alpha", type=float, nargs="+", required=True)
	a.add_argument("--bg", required=True)

	a = sub.add_parser("calc", help="arithmetic for values no other command gives, e.g. calc '2*pi*6779e3/5556'")
	a.add_argument("expr", nargs="+")

	args = p.parse_args()
	if extra(args):
		return
	if args.cmd == "blackbody":
		for T in args.kelvin:
			rgb = blackbody_linear(T)
			if args.white:
				rgb = white_balance(rgb, args.white)
				top = max(rgb)
				rgb = tuple(c / top for c in rgb)
			print(f"{T:.0f} K  {lin_to_hex(rgb)}" + (f"  (white = {args.white:.0f} K)" if args.white else ""))
	elif args.cmd == "cct":
		for h in args.hex:
			T, duv = cct(h)
			print(f"{h}  CCT {T} K  Duv {duv:+.4f}  {'on the blackbody locus' if abs(duv) < 0.006 else 'off the locus'}")
	elif args.cmd == "oklch":
		for h in args.hex:
			L, C, H = oklch(h)
			print(f"{h}  L {L:.4f}  C {C:.4f}  h {H:.1f}")
	elif args.cmd == "ramp":
		light = tuple(c * a * args.exposure for c, a in zip(lin(args.light), lin(args.albedo)))
		if args.incidence is not None:
			light = tuple(c * math.sin(math.radians(args.incidence)) for c in light)
		bg = tuple(c * args.exposure for c in lin(args.background))
		distances = args.distances if args.distances else [args.start + i * args.step for i in range(args.steps)]
		prev = None
		for d in distances:
			obj = light
			if args.inverse_square:
				r = args.inverse_square + d - distances[0]
				obj = tuple(c * (args.inverse_square / r) ** 2 for c in light)
			lit = koschmieder(obj, bg, args.sigma, d)
			h = lin_to_hex(lit)
			L = oklch(h)[0]
			print(f"d {d:7.2f} m  {h}  OKLCH L {L:.4f}" + (f"  dL {L - prev:+.4f}" if prev is not None else "") + clip_note(lit))
			prev = L
	elif args.cmd == "sun":
		haze = 3.912 / (args.visibility * 1000) if args.visibility else 0.0
		for e in args.elevation:
			c = tuple(x * args.exposure for x in sun_linear(e, args.altitude, args.kelvin, haze_sigma=haze))
			if args.white:
				c = white_balance(c, args.white)
			print(f"elevation {e:5.1f} deg  {lin_to_hex(c)}  airmass {airmass(e):.2f}")
	elif args.cmd == "sun-elevation":
		for hr in args.hour:
			print(f"hour {hr:5.2f}  elevation {sun_elevation(args.lat, args.day, hr):6.2f} deg")
	elif args.cmd == "fresnel":
		for ang in args.angle:
			print(f"{ang:5.1f} deg  R {fresnel(ang, n2=args.n):.3f}")
	elif args.cmd == "apca":
		for b in args.bg:
			t = over_srgb(args.text, args.alpha, b)
			print(f"{args.text} at {args.alpha} on {b} = {t}  Lc {apca(t, b):.1f}")
	elif args.cmd == "fall":
		global_g = args.g
		vt, g_eff, tau = fall_params(args.mass, args.rho_body, args.rho_fluid, args.cd, args.area, args.ca)
		g_eff *= global_g / G
		if not math.isinf(vt):
			vt = math.copysign(math.sqrt(abs(vt * vt * global_g / G)), vt)
			tau = abs(vt / g_eff)
		if g_eff == 0:
			print("no net force (weightless, or the body has the fluid's density): it does not fall. Use coast for a pushed body.")
			return
		T = fall_time(args.distance, vt, g_eff)
		css, err = css_linear(lambda t: fall_distance(t, vt, g_eff), T)
		print(f"g' {g_eff:.3f} m/s^2  v_t {vt:.3f} m/s  tau {tau:.3f} s  T/tau {T / tau if not math.isinf(tau) else 0:.2f}")
		print(f"time to travel {args.distance} m: {T:.3f} s  ({'rises' if g_eff < 0 else 'falls'})")
		print(f"CSS easing (max error {err:.4f}): {css}")
		if math.isinf(vt):
			print("no drag: exact CSS easing is cubic-bezier(0.3333, 0, 0.6667, 0.3333)")
	elif args.cmd == "coast":
		if args.mass is not None:
			args.drag_length = 2 * args.mass / (args.rho * args.cd * args.area)
			print(f"drag length L = 2m/(rho Cd A) = {args.drag_length:.4f} m")
		if args.tau is not None:
			T = -args.tau * math.log(args.until)
			fn = lambda t: coast_distance(t, args.v0, tau=args.tau)
		else:
			T = args.drag_length / args.v0 * (1 / args.until - 1)
			fn = lambda t: coast_distance(t, args.v0, drag_length=args.drag_length)
		css, err = css_linear(fn, T)
		print(f"time to {args.until:.0%} of v0: {T:.3f} s  distance {fn(T):.3f} m")
		if args.distance is not None:
			lo, hi = 0.0, T * 1000
			for _ in range(100):
				mid = (lo + hi) / 2
				lo, hi = (mid, hi) if fn(mid) < args.distance else (lo, mid)
			print(f"time to travel {args.distance} m: {hi:.3f} s" if fn(T * 1000) >= args.distance else f"never reaches {args.distance} m")
		print(f"CSS easing (max error {err:.4f}): {css}")
	elif args.cmd == "spring":
		if args.mass is not None:
			args.period = 2 * math.pi * math.sqrt(args.mass / args.stiffness)
			args.zeta = args.damping / (2 * math.sqrt(args.stiffness * args.mass))
			print(f"zeta {args.zeta:.4f}  natural period {args.period:.4f} s")
		T = spring_settle(args.zeta, args.period, tol=0.005)
		w0 = 2 * math.pi / args.period
		over = math.exp(-math.pi * args.zeta / math.sqrt(1 - args.zeta ** 2)) if args.zeta < 1 else 0.0
		css, err = css_linear(lambda t: spring_position(t, args.zeta, args.period), T, end=1.0)
		print(f"omega0 {w0:.3f} rad/s  overshoot {over:.1%}  settle to 0.5%: {T:.3f} s")
		print(f"for a mass m: stiffness = m * {w0 * w0:.3f}, damping = m * {2 * args.zeta * w0:.3f}")
		print(f"CSS easing (max error {err:.4f}): {css}")
	elif args.cmd == "periods":
		for lam in args.wavelength:
			print(f"wave lambda {lam} m  depth {args.depth} m  T {wave_period(lam, args.depth, args.g):.2f} s  phase speed {lam / wave_period(lam, args.depth, args.g):.2f} m/s")
		for L in args.pendulum:
			print(f"pendulum L {L} m  T {pendulum_period(L, args.g):.2f} s")
		if args.roll:
			print(f"roll B {args.roll[0]} m GM {args.roll[1]} m  T {roll_period(*args.roll):.2f} s")
		for d in args.heave:
			print(f"heave draft {d} m  T {heave_period(d, g=args.g):.2f} s")
		if args.drift:
			print(f"drift {args.drift[0]} m at {args.drift[1]} m/s  T {args.drift[0] / args.drift[1]:.2f} s")


def extra(args):
	if args.cmd == "scale":
		ppm = args.size_px / args.size_m
		print(f"{ppm:.4f} px/m  g_px {args.g * ppm * args.s ** 2:.2f} px/s^2")
		if args.screen_px:
			print(f"screen {args.screen_px} px = {args.screen_px / ppm:.2f} m")
		for m in args.m:
			print(f"{m:g} m = {m * ppm:.2f} px")
	elif args.cmd == "sigma":
		if args.water:
			print("sigma 0.34 0.0565 0.0092  (pure water absorption at 650/550/450 nm, Pope & Fry 1997)")
		else:
			sg = sigma_air(args.altitude, args.visibility)
			print(f"sigma {sg[0]:.4g} {sg[1]:.4g} {sg[2]:.4g}  (air at {args.altitude} m, visibility {args.visibility or 'clear'} km)")
	elif args.cmd == "sky":
		haze = 3.912 / (args.visibility * 1000) if args.visibility else 0.0
		for v in args.view:
			c = tuple(x * args.exposure for x in sky_linear(v, args.sun_elevation, args.azimuth, args.altitude, haze, args.kelvin))
			if args.white:
				c = white_balance(c, args.white)
			print(f"view {v:5.1f} deg  {lin_to_hex(c)}{clip_note(c)}")
	elif args.cmd == "exposure":
		for lx in args.lux:
			print(f"{lx:g} lx  exposure {exposure_for(lx):.4f}")
	elif args.cmd == "slide":
		a_dec = args.mu * args.g
		T = args.v0 / a_dec
		print(f"stops in {T:.3f} s after {args.v0 ** 2 / (2 * a_dec):.3f} m")
		print("CSS easing (exact): cubic-bezier(0.3333, 0.6667, 0.6667, 1)")
	elif args.cmd == "reach":
		T = 1.875 * args.distance / args.vpeak
		css, err = css_linear(min_jerk, 1.0)
		print(f"duration {T:.3f} s")
		print(f"CSS easing (max error {err:.4f}): {css}")
	elif args.cmd == "parallax":
		for z in args.z:
			print(f"z {z:g} m  speed ratio {args.z[0] / z:.4f}" + (f"  crosses in {args.period * z / args.z[0]:.2f} s" if args.period else ""))
	elif args.cmd == "bounce" and args.g == 0:
		print("no gravity: a body that hits a surface leaves it at e times its speed and does not come back. Use coast.")
	elif args.cmd == "bounce":
		h, t, k = args.height, math.sqrt(2 * args.height / args.g), 0
		print(f"falls {h:g} m in {t:.3f} s")
		while h > args.height * 0.01 and k < 20:
			h *= args.e ** 2
			k += 1
			print(f"bounce {k}: height {h:.4f} m, air time {2 * math.sqrt(2 * h / args.g):.3f} s")
	elif args.cmd == "calc":
		names = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
		for e in args.expr:
			if set(e) - set("0123456789.+-*/()%, eEabcdefghijklmnopqrstuvwxyz") or re.search(r"\.\s*[a-z]", e):
				raise SystemExit(f"calc takes arithmetic and math functions only: {e}")
			print(f"{e} = {eval(e, {'__builtins__': {}}, names):.6g}")
	elif args.cmd == "over":
		for a in args.alpha:
			print(f"{args.top} at {a} over {args.bg} = {over_srgb(args.top, a, args.bg)}")
	else:
		return False
	return True


if __name__ == "__main__":
	main()
