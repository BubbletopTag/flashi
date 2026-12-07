"""Example word list: job terms in Mexican Spanish. Copy this file, change the rows, build with
    python scripts/build_wordlist_decks.py examples/wordlist_jobs_mx.py OUT_DIR
Rows: (term, meaning, other English answers, example, example in English, note, hint override ["" = blank the term],
       [other Spanish answers that count])
"""
NAME = "Job_Spanish_MX"
TITLE = "Job Spanish (Mexico)"
PARENT = "Spanish::Jobs (Mexico)"
DIALECT = "mx"            # Edge voices: Dalia for the terms, Jorge for the examples

# Keep the ids of the first build, so re-importing an updated list updates the same cards. A new list does not need these.
FILE_PREFIX = "jobmx"
GUID_NS = ("job-terms", "mx")
MODEL_SEED = "flashi-job-terms-v1"
MODEL_NAME = "Job Term (audio, both ways)"
DECK_ID_FMT = "jobs-{key}-mx"
FLASHLET_ID_FMT = "job-spanish-mx-{key}"

# (Spanish term, English meaning, other English answers that count, example, example in English, note,
#  hint override, [other Spanish answers that count])
CORE = [
    ("medio tiempo", "part-time", ["part time", "half time", "part-time job"],
     "Busco un trabajo de medio tiempo.", "I'm looking for a part-time job.",
     "Also \"tiempo parcial.\" People often say \"part time\" in English too.", "",
     ["de medio tiempo", "tiempo parcial", "a tiempo parcial"]),
    ("tiempo completo", "full-time", ["full time", "full-time job"],
     "¿El puesto es de tiempo completo?", "Is the position full-time?",
     "Job ads also say \"jornada completa.\"", "", ["de tiempo completo", "jornada completa"]),
    ("las horas", "hours", ["hours", "the hours"],
     "¿Cuántas horas a la semana voy a trabajar?", "How many hours a week will I work?",
     "\"El horario\" is the schedule: which hours of the day you work.", ""),
    ("los días", "days", ["days", "the days"],
     "¿Qué días necesita que trabaje?", "Which days do you need me to work?",
     "\"Día\" ends in -a but is masculine: el día, los días.", ""),
    ("disponible cualquier día", "available any day", ["free any day", "free every day", "available every day", "open any day", "available"],
     "Estoy disponible cualquier día de la semana.", "I'm available any day of the week.",
     "\"Estoy libre cualquier día\" is more casual. The noun is \"la disponibilidad\": \"Tengo disponibilidad de horario.\"", "",
     ["libre cualquier día", "estoy libre cualquier día", "estoy disponible cualquier día", "tengo disponibilidad cualquier día"]),
    ("la entrevista", "interview", ["interview", "the interview", "job interview"],
     "Tengo una entrevista mañana a las diez.", "I have an interview tomorrow at ten.",
     "\"La entrevista de trabajo\" is a job interview.", "", ["entrevista de trabajo"]),
    ("la fábrica", "factory", ["factory", "the factory", "plant"],
     "Trabajé en una fábrica dos años.", "I worked in a factory for two years.",
     "\"La planta\" (plant) is also used for large factories.", "", ["la planta"]),
    ("el lavaplatos", "dishwasher", ["dishwasher", "the dishwasher", "dish washer", "dishwasher (person)"],
     "Busco trabajo de lavaplatos en un restaurante.", "I'm looking for a dishwasher job at a restaurant.",
     "In Mexico you'll also hear \"lavatrastes\" (\"los trastes\" are the dishes). \"Lavaplatos\" is also the dishwasher machine.", "",
     ["lavatrastes", "el lavatrastes"]),
]

MORE = [
    ("buscar trabajo", "to look for work", ["look for work", "to look for a job", "look for a job", "job hunting"],
     "Estoy buscando trabajo.", "I'm looking for work.", "Also \"buscar empleo.\"", "Estoy ___ . (I'm looking for work.)",
     ["buscar empleo", "buscando trabajo"]),
    ("¿Están contratando?", "Are you hiring?", ["are you hiring", "is anyone hiring", "do you have openings"],
     "Buenas tardes, ¿están contratando ahora?", "Good afternoon, are you hiring now?",
     "Also \"¿Tienen vacantes?\" (do you have openings?). A good first question when you walk in.", "",
     ["están contratando", "estan contratando", "tienen vacantes", "¿tienen vacantes?"]),
    ("la solicitud", "application", ["application", "the application", "job application", "application form"],
     "¿Dónde puedo llenar la solicitud?", "Where can I fill out the application?",
     "\"La solicitud de empleo\" is the full name. \"Llenar\" is to fill out.", "", ["solicitud de empleo"]),
    ("el currículum", "résumé", ["resume", "resumé", "cv", "the resume", "the résumé"],
     "Traje mi currículum.", "I brought my résumé.", "Also \"el CV\" (say \"ce uve\").", "", ["el cv", "el currículo", "currículo"]),
    ("la experiencia", "experience", ["experience", "the experience"],
     "Tengo dos años de experiencia.", "I have two years of experience.", "", ""),
    ("el horario", "schedule", ["schedule", "the schedule", "work schedule", "timetable"],
     "¿Cuál es el horario?", "What's the schedule?", "\"Las horas\" are the hours; \"el horario\" is when you work them.", ""),
    ("el turno", "shift", ["shift", "the shift"],
     "Prefiero el turno vespertino.", "I prefer the afternoon shift.",
     "\"Matutino\" is morning, \"vespertino\" afternoon, \"nocturno\" night.", ""),
    ("los fines de semana", "weekends", ["weekends", "the weekends", "on weekends"],
     "Sí puedo trabajar los fines de semana.", "I can work weekends.", "\"Fin de semana\" is the same in the singular.", ""),
    ("de lunes a viernes", "Monday to Friday", ["monday through friday", "monday to friday", "mon-fri", "weekdays"],
     "Estoy disponible de lunes a viernes.", "I'm available Monday to Friday.", "", ""),
    ("el sueldo", "pay", ["salary", "wage", "wages", "the pay", "the salary", "pay"],
     "¿Cuánto es el sueldo?", "How much is the pay?", "\"El pago\" and \"la paga\" are also used.", "", ["el pago", "la paga"]),
    ("por hora", "per hour", ["hourly", "an hour", "each hour", "by the hour"],
     "¿Cuánto pagan por hora?", "How much do you pay per hour?", "", ""),
    ("¿Cuándo puedo empezar?", "When can I start?", ["when can i start", "when do i start", "when can i begin"],
     "¿Cuándo puedo empezar a trabajar?", "When can I start working?", "\"Puedo empezar mañana\" is \"I can start tomorrow.\"", "",
     ["cuándo puedo empezar", "cuando puedo empezar", "¿cuándo empiezo?"]),
    ("el gerente", "manager", ["manager", "the manager", "boss"],
     "Quisiera hablar con el gerente, por favor.", "I'd like to speak with the manager, please.",
     "\"La gerente\" for a woman. \"El encargado\" (the person in charge) is also common.", "", ["el encargado", "la gerente"]),
    ("el cajero", "cashier", ["cashier", "the cashier", "cashier (man)"],
     "Trabajé de cajero en una tienda.", "I worked as a cashier in a store.", "\"La cajera\" for a woman.", "", ["la cajera"]),
    ("el cocinero", "cook", ["cook", "the cook", "chef", "line cook"],
     "Tengo experiencia como cocinero.", "I have experience as a cook.", "\"La cocinera\" for a woman.", "", ["la cocinera"]),
    ("las referencias", "references", ["references", "the references"],
     "Puedo darle mis referencias.", "I can give you my references.", "", ""),
    ("el mesero", "waiter", ["waiter", "the waiter", "server", "waitress"],
     "Trabajé de mesero en un restaurante.", "I worked as a waiter at a restaurant.", "\"La mesera\" for a woman.", "", ["la mesera"]),
    ("el empacador", "bagger", ["bagger", "packer", "the bagger", "bag boy", "grocery bagger"],
     "Busco trabajo de empacador en el súper.", "I'm looking for a bagger job at the supermarket.",
     "\"La empacadora\" for a woman. \"El súper\" is the supermarket.", "", ["la empacadora"]),
    ("el almacén", "warehouse", ["warehouse", "the warehouse", "stockroom", "storeroom"],
     "Puedo trabajar en el almacén.", "I can work in the warehouse.", "", ""),
    ("lavar los trastes", "to wash the dishes", ["wash dishes", "to wash dishes", "wash the dishes", "do the dishes"],
     "Sé lavar los trastes y limpiar la cocina.", "I know how to wash dishes and clean the kitchen.",
     "\"Los trastes\" is the Mexican word for the dishes. \"Los platos\" also works.", "", ["lavar trastes", "lavar los platos"]),
]

GROUPS = [
    ("core", "Core", CORE, "part-time, full-time, hours, days, available any day, interview, factory, dishwasher."),
    ("more", "More", MORE, "Asking about work, schedules and pay, and job titles for a restaurant, a store or a factory."),
]
