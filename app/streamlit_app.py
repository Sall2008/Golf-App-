from datetime import date, datetime, time
from html import escape
from pathlib import Path
import sys

import folium
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from golf_friends.config import (
    DEFAULT_GEOFENCE_RADIUS_METERS,
    DEFAULT_GOLF_COURSE_LATITUDE,
    DEFAULT_GOLF_COURSE_LONGITUDE,
    DEFAULT_GOLF_COURSE_NAME,
)
from golf_friends.course_layout import BOCHUMER_GOLFCLUB_HOLES
from golf_friends.models import FriendStatus
from golf_friends.services import FriendService
from golf_friends.visits import JsonVisitRepository, PlannedVisit, VisitService


HERO_IMAGE_URL = (
    "https://www.bochumer-golfclub.de/images/der_platz/platzthumbs/luftbild.jpg"
)


def get_friend_service() -> FriendService:
    return FriendService()


def get_visit_service() -> VisitService:
    return VisitService(JsonVisitRepository())


def init_settings() -> None:
    defaults = {
        "course_latitude": DEFAULT_GOLF_COURSE_LATITUDE,
        "course_longitude": DEFAULT_GOLF_COURSE_LONGITUDE,
        "radius_meters": DEFAULT_GEOFENCE_RADIUS_METERS,
        "show_holes": False,
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def get_initials(name: str) -> str:
    parts = [part for part in name.strip().split() if part]
    if not parts:
        return "?"
    return "".join(part[0].upper() for part in parts[:2])


def format_updated_at(value: str | None) -> str:
    if not value:
        return "Noch nicht aktualisiert"
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return "Aktualisiert"
    return parsed.strftime("%d.%m.%Y, %H:%M")


def format_visit_date(value: str) -> str:
    parsed = date.fromisoformat(value)
    today = date.today()
    if parsed == today:
        return "Heute"
    if parsed == date.fromordinal(today.toordinal() + 1):
        return "Morgen"
    return parsed.strftime("%d.%m.%Y")


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --pine-950: #0b2017;
            --pine-900: #123525;
            --pine-800: #184832;
            --pine-700: #206442;
            --fairway: #198754;
            --gold: #d8a33a;
            --sky: #d7e7ee;
            --paper: #fbfcf7;
            --mist: #eef5ef;
            --line: #d8e5d9;
            --text: #172820;
            --muted: #607167;
            --white-soft: rgba(255, 255, 255, .88);
        }
        .stApp {
            background:
                radial-gradient(circle at 12% 0%, rgba(216, 163, 58, .18), transparent 28%),
                radial-gradient(circle at 88% 4%, rgba(91, 142, 163, .16), transparent 30%),
                linear-gradient(180deg, #f7faf3 0%, #eef5ef 56%, #fbfcf7 100%);
            color: var(--text);
        }
        .block-container {
            max-width: 1280px;
            padding-top: 1.05rem;
            padding-bottom: 3rem;
        }
        [data-testid="stSidebar"], [data-testid="collapsedControl"] {
            display: none;
        }
        .club-hero {
            position: relative;
            overflow: hidden;
            border: 1px solid rgba(216, 230, 216, .95);
            border-radius: 8px;
            min-height: 350px;
            display: flex;
            flex-direction: column;
            justify-content: flex-end;
            padding: 1.6rem;
            margin-bottom: 1.05rem;
            background:
                linear-gradient(90deg, rgba(11, 32, 23, .94) 0%, rgba(18, 53, 37, .70) 48%, rgba(18, 53, 37, .18) 100%),
                linear-gradient(0deg, rgba(11, 32, 23, .90) 0%, rgba(11, 32, 23, .04) 66%),
                var(--hero-image);
            background-size: cover;
            background-position: center;
            box-shadow: 0 22px 54px rgba(22, 51, 35, .16);
        }
        .club-kicker {
            color: #f2d99c;
            font-size: .78rem;
            font-weight: 850;
            letter-spacing: .09em;
            text-transform: uppercase;
            margin-bottom: .38rem;
        }
        .club-title {
            color: white;
            font-size: 3.35rem;
            line-height: 1.02;
            font-weight: 900;
            margin: 0;
        }
        .club-copy {
            color: #edf6ef;
            max-width: 760px;
            font-size: 1.02rem;
            margin: .66rem 0 0 0;
        }
        .hero-meta {
            display: flex;
            flex-wrap: wrap;
            gap: .55rem;
            margin-top: 1rem;
        }
        .hero-chip {
            display: inline-flex;
            align-items: center;
            border: 1px solid rgba(255, 255, 255, .24);
            background: rgba(255, 255, 255, .13);
            color: #fbfff7;
            border-radius: 999px;
            padding: .34rem .7rem;
            font-size: .86rem;
            font-weight: 760;
        }
        div[data-testid="stMetric"] {
            background: var(--white-soft);
            border: 1px solid var(--line);
            border-radius: 8px;
            padding: .92rem 1rem;
            box-shadow: 0 10px 26px rgba(22, 51, 35, .065);
        }
        div[data-testid="stTabs"] button {
            font-weight: 760;
        }
        .panel-title {
            display: flex;
            align-items: baseline;
            justify-content: space-between;
            gap: 1rem;
            margin: .5rem 0 .75rem 0;
        }
        .panel-title h3 {
            margin: 0;
            color: var(--pine-900);
            font-size: 1.26rem;
        }
        .panel-title span {
            color: var(--muted);
            font-size: .9rem;
        }
        .map-shell {
            border: 1px solid var(--line);
            border-radius: 8px;
            overflow: hidden;
            background: white;
            box-shadow: 0 18px 44px rgba(22, 51, 35, .13);
        }
        .map-note, .empty-panel {
            border: 1px solid #d7e3d8;
            background: rgba(255,255,255,.74);
            border-radius: 8px;
            padding: 1rem;
            color: var(--muted);
            margin-top: .9rem;
        }
        .leaflet-popup-content-wrapper {
            border-radius: 8px;
        }
        .map-popup-title {
            font-weight: 850;
            color: #123525;
            margin-bottom: .2rem;
        }
        .map-popup-meta {
            color: #5d6e64;
            font-size: .86rem;
        }
        .person-label, .hole-label {
            background: #123525;
            border: 1px solid rgba(255,255,255,.84);
            border-radius: 999px;
            color: white;
            font-weight: 850;
            padding: .18rem .5rem;
            box-shadow: 0 8px 18px rgba(22, 51, 35, .2);
            white-space: nowrap;
        }
        .hole-label {
            background: var(--gold);
            color: #173323;
            border-color: rgba(255,255,255,.92);
        }
        .legend {
            display: flex;
            flex-wrap: wrap;
            gap: .65rem;
            margin: .72rem 0 0 0;
        }
        .legend-item {
            display: inline-flex;
            align-items: center;
            gap: .42rem;
            color: var(--muted);
            font-size: .88rem;
        }
        .dot-green, .dot-ring, .dot-club, .dot-hole {
            width: .72rem;
            height: .72rem;
            border-radius: 999px;
            display: inline-block;
        }
        .dot-green { background: var(--fairway); }
        .dot-club { background: var(--pine-800); }
        .dot-hole { background: var(--gold); }
        .dot-ring { background: rgba(43,107,78,.22); border: 1px solid #2b6b4e; }
        .friend-grid, .visit-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: .85rem;
        }
        .friend-card, .visit-card {
            display: grid;
            grid-template-columns: 3rem 1fr;
            gap: .82rem;
            align-items: center;
            border: 1px solid var(--line);
            background: rgba(255, 255, 255, .86);
            border-radius: 8px;
            padding: .9rem;
            box-shadow: 0 10px 28px rgba(22, 51, 35, .065);
        }
        .visit-card {
            grid-template-columns: 4.4rem 1fr;
        }
        .avatar-on, .avatar-off, .date-badge {
            width: 3rem;
            height: 3rem;
            border-radius: 999px;
            display: grid;
            place-items: center;
            font-weight: 850;
            color: white;
        }
        .avatar-on { background: var(--fairway); }
        .avatar-off { background: #8d9a92; }
        .date-badge {
            width: 4.1rem;
            border-radius: 8px;
            background: linear-gradient(135deg, var(--pine-800), #2c7753);
            font-size: .8rem;
            text-align: center;
            padding: .2rem;
        }
        .friend-card-name, .visit-name {
            font-weight: 850;
            color: var(--text);
            margin-bottom: .16rem;
        }
        .friend-card-meta, .visit-meta {
            color: var(--muted);
            font-size: .86rem;
        }
        .pill-on, .pill-off, .visit-pill {
            display: inline-flex;
            width: fit-content;
            border-radius: 999px;
            padding: .24rem .58rem;
            font-size: .78rem;
            white-space: nowrap;
            font-weight: 820;
            margin-top: .45rem;
        }
        .pill-on { background: #dff4e8; color: #11623e; }
        .pill-off { background: #edf0ed; color: #53615a; }
        .visit-pill { background: #fff1cc; color: #765314; }
        @media (max-width: 760px) {
            .club-title { font-size: 2.15rem; }
            .club-hero { min-height: 280px; }
            .friend-grid, .visit-grid { grid-template-columns: 1fr; }
            .block-container { padding-top: .8rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(radius_meters: int) -> None:
    st.markdown(
        f"""
        <section class="club-hero" style="--hero-image: url('{HERO_IMAGE_URL}');">
            <div class="club-kicker">Bochumer Golfclub</div>
            <h1 class="club-title">Golf Friends</h1>
            <p class="club-copy">Sehen, wer gerade auf dem Platz ist, wo die Freunde ungefaehr sind und wer demnaechst eine Runde plant.</p>
            <div class="hero-meta">
                <span class="hero-chip">{escape(DEFAULT_GOLF_COURSE_NAME)}</span>
                <span class="hero-chip">Live-Karte</span>
                <span class="hero-chip">Radius {radius_meters} m</span>
                <span class="hero-chip">Kalender</span>
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_metrics(friend_service: FriendService, visit_service: VisitService) -> None:
    friends = friend_service.list_friends()
    on_course = [friend for friend in friends if friend.status == FriendStatus.ON_COURSE]
    with_location = friend_service.list_friends_on_course_with_location()
    upcoming = visit_service.list_upcoming_visits(date.today())

    col_a, col_b, col_c, col_d = st.columns(4)
    col_a.metric("Freunde", len(friends))
    col_b.metric("Jetzt am Platz", len(on_course))
    col_c.metric("Auf Karte", len(with_location))
    col_d.metric("Geplant", len(upcoming))


def make_popup(title: str, *lines: str) -> folium.Popup:
    body = "".join(f"<div class='map-popup-meta'>{escape(line)}</div>" for line in lines if line)
    html = f"<div class='map-popup-title'>{escape(title)}</div>{body}"
    return folium.Popup(html, max_width=260)


def get_folium_map(
    service: FriendService,
    course_latitude: float,
    course_longitude: float,
    radius_meters: int,
    show_holes: bool,
) -> folium.Map:
    friends_on_map = service.list_friends_on_course_with_location()
    course_location = [course_latitude, course_longitude]

    map_object = folium.Map(
        location=course_location,
        zoom_start=16,
        tiles=None,
        control_scale=True,
        prefer_canvas=True,
    )
    folium.TileLayer("CartoDB positron", name="Hell", control=True).add_to(map_object)
    folium.TileLayer("OpenStreetMap", name="Standard", control=True).add_to(map_object)

    folium.Circle(
        location=course_location,
        radius=radius_meters,
        color="#184832",
        weight=2,
        fill=True,
        fill_color="#2b6b4e",
        fill_opacity=0.18,
        popup=make_popup(DEFAULT_GOLF_COURSE_NAME, f"Golfplatz-Radius: {radius_meters} m"),
    ).add_to(map_object)

    folium.Marker(
        location=course_location,
        tooltip=DEFAULT_GOLF_COURSE_NAME,
        popup=make_popup(DEFAULT_GOLF_COURSE_NAME, "Club-Mittelpunkt", f"Radius: {radius_meters} m"),
        icon=folium.Icon(color="green", icon="flag", prefix="fa"),
    ).add_to(map_object)

    if show_holes:
        holes_layer = folium.FeatureGroup(name="Schematische Bahnen", show=True)
        for hole in BOCHUMER_GOLFCLUB_HOLES:
            folium.PolyLine(
                locations=[list(point) for point in hole.path],
                color="#d8a33a",
                weight=4,
                opacity=0.82,
                tooltip=f"Bahn {hole.number} · Par {hole.par}",
                popup=make_popup(
                    f"Bahn {hole.number}",
                    f"Par {hole.par}",
                    "Experimenteller Platzhalter, nicht GPS-genau.",
                ),
            ).add_to(holes_layer)
            folium.CircleMarker(
                location=list(hole.green),
                radius=6,
                color="#ffffff",
                weight=2,
                fill=True,
                fill_color="#d8a33a",
                fill_opacity=0.95,
                tooltip=f"Gruen Bahn {hole.number}",
                popup=make_popup(f"Gruen Bahn {hole.number}", f"Par {hole.par}"),
            ).add_to(holes_layer)
            folium.Marker(
                location=list(hole.label_position),
                icon=folium.DivIcon(html=f"<div class='hole-label'>{hole.number}</div>"),
            ).add_to(holes_layer)
        holes_layer.add_to(map_object)

    for friend in friends_on_map:
        if friend.last_latitude is None or friend.last_longitude is None:
            continue

        location = [friend.last_latitude, friend.last_longitude]
        distance = friend.last_distance_meters or 0
        folium.CircleMarker(
            location=location,
            radius=10,
            color="#ffffff",
            weight=3,
            fill=True,
            fill_color="#198754",
            fill_opacity=0.94,
            tooltip=friend.name,
            popup=make_popup(
                friend.name,
                "Aktuell auf dem Golfplatz",
                f"{distance:.0f} m vom Club-Mittelpunkt",
                format_updated_at(friend.updated_at),
            ),
        ).add_to(map_object)
        folium.Marker(
            location=location,
            icon=folium.DivIcon(
                html=f"<div class='person-label'>{escape(get_initials(friend.name))}</div>"
            ),
        ).add_to(map_object)

    folium.LayerControl(position="topright", collapsed=True).add_to(map_object)
    return map_object


def render_live_tab(
    service: FriendService,
    course_latitude: float,
    course_longitude: float,
    radius_meters: int,
    show_holes: bool,
) -> None:
    st.markdown(
        """
        <div class="panel-title">
            <h3>Live-Karte</h3>
            <span>Anzeige statt Check-in</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="map-shell">', unsafe_allow_html=True)
    map_html = get_folium_map(
        service,
        course_latitude,
        course_longitude,
        radius_meters,
        show_holes,
    ).get_root().render()
    st.iframe(map_html, width="stretch", height=820)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(
        """
        <div class="legend">
            <span class="legend-item"><span class="dot-ring"></span>Golfplatz-Radius</span>
            <span class="legend-item"><span class="dot-club"></span>Club</span>
            <span class="legend-item"><span class="dot-hole"></span>Schematische Bahnen</span>
            <span class="legend-item"><span class="dot-green"></span>Freigegebener Live-Standort</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not service.list_friends_on_course_with_location():
        st.markdown(
            """
            <div class="map-note">
                Noch keine freigegebenen Live-Standorte auf dem Golfplatz. In der spaeteren Version wuerde das Handy den Status automatisch im Hintergrund aktualisieren, wenn Standortfreigabe aktiv ist.
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_friend_cards(service: FriendService) -> None:
    friends = service.list_friends()
    if not friends:
        st.markdown(
            '<div class="empty-panel">Noch keine Freunde eingetragen.</div>',
            unsafe_allow_html=True,
        )
        return

    cards = []
    for friend in friends:
        is_on_course = friend.status == FriendStatus.ON_COURSE
        avatar_class = "avatar-on" if is_on_course else "avatar-off"
        pill_class = "pill-on" if is_on_course else "pill-off"
        distance = ""
        if friend.last_distance_meters is not None:
            distance = f" · {friend.last_distance_meters:.0f} m vom Club"
        cards.append(
            f"""
            <article class="friend-card">
                <div class="{avatar_class}">{escape(get_initials(friend.name))}</div>
                <div>
                    <div class="friend-card-name">{escape(friend.name)}</div>
                    <div class="friend-card-meta">{escape(format_updated_at(friend.updated_at))}{distance}</div>
                    <span class="{pill_class}">{friend.status.value}</span>
                </div>
            </article>
            """
        )

    st.markdown('<div class="friend-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)


def render_friends_tab(service: FriendService) -> None:
    st.markdown(
        """
        <div class="panel-title">
            <h3>Freunde</h3>
            <span>Aktueller Status</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_friend_cards(service)


def render_visit_cards(visits: list[PlannedVisit]) -> None:
    if not visits:
        st.markdown(
            '<div class="empty-panel">Noch keine geplanten Runden eingetragen.</div>',
            unsafe_allow_html=True,
        )
        return

    cards = []
    for visit in visits:
        cards.append(
            f"""
            <article class="visit-card">
                <div class="date-badge">{escape(format_visit_date(visit.visit_date))}</div>
                <div>
                    <div class="visit-name">{escape(visit.name)}</div>
                    <div class="visit-meta">{escape(visit.start_time)} bis {escape(visit.end_time)} Uhr</div>
                    <span class="visit-pill">Geplante Runde</span>
                </div>
            </article>
            """
        )
    st.markdown('<div class="visit-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)


def render_calendar_tab(visit_service: VisitService) -> None:
    st.markdown(
        """
        <div class="panel-title">
            <h3>Kalender</h3>
            <span>Wann bist du am Platz?</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        with st.form("planned_visit_form", clear_on_submit=False):
            col_a, col_b = st.columns([1.15, 1])
            with col_a:
                name = st.text_input("Name", placeholder="Max")
                visit_date = st.date_input("Datum", value=date.today())
            with col_b:
                start_time = st.time_input("Von", value=time(10, 0), step=1800)
                end_time = st.time_input("Bis", value=time(14, 0), step=1800)
            submitted = st.form_submit_button("Zeit eintragen")

        if submitted:
            try:
                visit = visit_service.add_visit(name, visit_date, start_time, end_time)
                st.success(
                    f"{visit.name} ist fuer {format_visit_date(visit.visit_date)} von {visit.start_time} bis {visit.end_time} Uhr eingetragen."
                )
                st.rerun()
            except ValueError as error:
                st.error(str(error))

    st.markdown(
        """
        <div class="panel-title">
            <h3>Geplante Zeiten</h3>
            <span>Heute und demnaechst</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_visit_cards(visit_service.list_upcoming_visits(date.today()))


def render_settings_tab() -> None:
    st.markdown(
        """
        <div class="panel-title">
            <h3>Einstellungen</h3>
            <span>MVP-Konfiguration</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write(f"Golfplatz: **{DEFAULT_GOLF_COURSE_NAME}**")
    col_a, col_b = st.columns(2)
    with col_a:
        st.number_input("Latitude", key="course_latitude", format="%.6f")
        st.slider(
            "Radius in Metern",
            min_value=50,
            max_value=2000,
            step=50,
            key="radius_meters",
        )
    with col_b:
        st.number_input("Longitude", key="course_longitude", format="%.6f")
        st.checkbox("Schematische Bahnen anzeigen", key="show_holes")
    st.caption(
        "Die Basiskarte zeigt bereits vorhandene Lochnummern. "
        "Der schematische Layer ist nur ein Platzhalter, bis exakte GPS-Daten vorliegen."
    )
    st.info(
        "Automatische Standortaktualisierung ohne App-Oeffnung braucht spaeter eine Mobile-App oder PWA mit Hintergrund-Geofencing. Streamlit kann diesen Hintergrunddienst nicht zuverlaessig leisten."
    )


def main() -> None:
    st.set_page_config(page_title="Golf Friends", page_icon="⛳", layout="wide")
    init_settings()
    inject_styles()

    friend_service = get_friend_service()
    visit_service = get_visit_service()
    course_latitude = st.session_state.course_latitude
    course_longitude = st.session_state.course_longitude
    radius_meters = st.session_state.radius_meters
    show_holes = st.session_state.show_holes

    render_header(radius_meters)
    render_metrics(friend_service, visit_service)

    live_tab, friends_tab, calendar_tab, settings_tab = st.tabs(
        ["Live", "Freunde", "Kalender", "Einstellungen"]
    )
    with live_tab:
        render_live_tab(
            friend_service,
            course_latitude,
            course_longitude,
            radius_meters,
            show_holes,
        )
    with friends_tab:
        render_friends_tab(friend_service)
    with calendar_tab:
        render_calendar_tab(visit_service)
    with settings_tab:
        render_settings_tab()


if __name__ == "__main__":
    main()
