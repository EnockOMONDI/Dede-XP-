"""Shared navigation labels and route names for desktop and mobile menus."""


def navigation(request):
    return {
        "nav_tours": (
            ("Non-resident Safaris", "safari_non_resident", "Private Kenya journeys for international visitors"),
            ("Tembea Kenya", "tembea_kenya", "Resident-friendly escapes and local holidays"),
            ("Joining Safaris", "joining_safaris", "Scheduled small-group departures"),
        ),
        "nav_international": (
            ("Africa", "international_africa", "Wildlife, coast, culture and city journeys"),
            ("Middle East", "international_middle_east", "Culture, desert stays and city breaks"),
            ("Asia", "international_asia", "Food, culture, islands and city escapes"),
            ("Europe", "international_europe", "Heritage, rail, food and seasonal travel"),
            ("Honeymoons", "international_honeymoons", "Journeys made for two"),
            ("Festive Offers", "international_festive", "Seasonal travel for families and groups"),
        ),
        "nav_mice": (
            ("Corporate Meetings", "mice_meetings", "Boardrooms, retreats and executive programmes"),
            ("Incentive Travel", "incentive_travel", "Reward people with a memorable experience"),
            ("Conferences", "conferences", "Delegate logistics and destination support"),
            ("Events & Exhibitions", "events_exhibitions", "Launches, activations and trade events"),
            ("The Savannah", "the_savannah", "Corporate retreats and leadership safaris"),
            ("Bleisure Extensions", "bleisure_extensions", "Short safari and coast add-ons"),
        ),
        "nav_student": (
            ("School Getaways", "student_school_getaways", "Group holidays and learning retreats"),
            ("Educational Day Trips", "educational_day_trips", "Learning beyond the classroom"),
            ("World Scholar’s Cup", "world_scholars_cup", "Academic competition travel support"),
            ("Model United Nations", "model_united_nations", "Conference and delegation travel"),
            ("Coding & Robotics", "coding_robotics", "Technology-focused programmes"),
            ("Spain Football Camp", "spain_football", "Training and sports travel"),
            ("Spain Basketball Programme", "spain_basketball", "Team travel and training"),
            ("Spain Ski & Switzerland", "spain_ski", "Winter sport and cultural travel"),
            ("Cultural Exchanges", "cultural_exchanges", "Learning through respectful connection"),
        ),
        "nav_support": (
            ("Air & Charter Coordination", "air_charter", "Domestic flights and charter support"),
            ("Ground Transport & Logistics", "ground_transport", "Vehicles, transfers and movement"),
            ("Airport Meet & Assist", "airport_meet_assist", "Arrivals, departures and group reception"),
            ("SGR Rail Travel", "sgr_rail", "Tickets, transfers and coast connections"),
            ("Travel Documents & Visas", "travel_documents", "eTA, permits and documentation guidance"),
        ),
    }
