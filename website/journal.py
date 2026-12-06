from .content import page, section
from .editorial import KICC, KWS, RAIL


ARTICLES = {
    "first-kenya-safari": (
        page(
            "How to plan your first Kenya safari", "Dede journal",
            "Start with time on the ground, then choose where to spend it.",
            "Compare safari bases, vehicle options and inclusions before asking for your first Kenya itinerary.",
            sections=(
                section("Count full days, not calendar dates", "Arrival, departure and driving days reduce time for wildlife viewing. Mark those days first. If your schedule is tight, compare one base with several full days against a loop with a new lodge every night."),
                section("Decide what should drive the route", "A family might prioritise short drives and property age policies. A photographer may want control of departure time and vehicle seating. If conservation is the focus, check which visits are available and how the operator describes them."),
                section("Read the quote line by line", "Check guide and vehicle arrangements, park and conservancy fees, meals, transfers and optional activities. Confirm what happens if a flight changes or if weather affects an activity."),
                section("Prepare for the place you chose", "Review the park’s own rules for vehicle conduct, access and permitted activities. Pack for morning and evening conditions as well as midday temperatures, and check the carrier’s baggage rules for any light-aircraft legs."),
            ),
            faqs=(("Should my first safari be private or shared?", "Choose shared if a fixed itinerary and group schedule suit you. Consider private if timing, mobility, photography or family needs require more flexibility."),),
            cta="Explore Kenya safaris", cta_url="tours_safaris",
        ), (KWS,),
    ),
    "kenya-conference-brief": (
        page(
            "What to put in a Kenya conference brief", "Dede journal",
            "A usable brief helps venues and suppliers quote for the same event.",
            "Prepare a conference brief covering room layouts, delegate transport, event production and decision deadlines.",
            sections=(
                section("Start with headcounts by session", "Give the expected plenary, breakout, exhibition and dinner numbers separately. Identify any sessions that need a stage, interpretation, recording or remote attendance."),
                section("Draw the delegate journey", "Map how people get from airport to hotel, registration, sessions, dinner and back to their rooms. Identify any accessible transfer and room requirements without circulating personal details."),
                section("Label commitments and options", "List fixed dates, contracted suppliers and decisions still open. A proposal can then distinguish essential services from optional extensions and show where availability may affect the schedule."),
                section("Set a deadline for each handover", "Specify who signs off the rooming list, technical plan, final menu and transport manifest. Give suppliers one route for reporting changes and one person authorised to approve costs."),
            ),
            faqs=(("Can a venue quote before the agenda is final?", "An initial estimate can use working headcounts and layouts. Ask which assumptions affect the quote and what triggers a revised price."),),
            cta="Explore conference coordination", cta_url="conferences",
        ), (KICC,),
    ),
    "nairobi-to-coast-by-rail": (
        page(
            "Planning a Nairobi-to-coast trip by SGR", "Dede journal",
            "Build the journey around both station transfers and your onward plans on the coast.",
            "A practical guide to planning a Madaraka Express coast trip, from station transfers to luggage and hotel arrival.",
            sections=(
                section("Choose the right train for the door-to-door trip", "Work backwards from hotel arrival or an onward booking. Compare the train options in the Kenya Railways timetable and add time for reaching the station and continuing from the coast terminal."),
                section("Check tickets before sharing them with the group", "Use Kenya Railways channels and verify the passenger details, stations, class and date. Review current boarding identification, luggage and amendment rules directly with the operator."),
                section("Arrange the pickup point in advance", "Confirm where passengers will meet their driver and how you will communicate if the train is delayed. For a large group, count bags as well as seats when planning the vehicle."),
            ),
            faqs=(("Is the rail fare the whole transport budget?", "Allow separately for travel to the boarding station and onward from the arrival station unless those transfers are included in your quote."),),
            cta="Explore SGR travel support", cta_url="sgr_rail",
        ), (RAIL,),
    ),
}
