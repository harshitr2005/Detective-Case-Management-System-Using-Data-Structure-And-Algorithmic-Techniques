DEMO_CASES = [
    {"case_id": 101, "suspect_name": "Marcus Blackwood", "priority": "High", "status": "Under Investigation"},
    {"case_id": 102, "suspect_name": "Elena Vance", "priority": "High", "status": "Open"},
    {"case_id": 103, "suspect_name": "Victor Chen", "priority": "Medium", "status": "Open"},
    {"case_id": 104, "suspect_name": "Sophia Laurent", "priority": "High", "status": "Under Investigation"},
    {"case_id": 105, "suspect_name": "Dmitri Volkov", "priority": "Low", "status": "Open"},
    {"case_id": 106, "suspect_name": "Maya Lin", "priority": "Medium", "status": "Open"},
    {"case_id": 107, "suspect_name": "Arthur Pendelton", "priority": "Low", "status": "Closed"}
]

DEMO_CLUES = {
    101: [
        {"text": "Encrypted Ledger SSD", "strength": 9, "hours": 4},
        {"text": "Harbor CCTV Timestamp", "strength": 7, "hours": 3},
        {"text": "Fingerprint on Vault Dial", "strength": 8, "hours": 4},
        {"text": "Burned Burner SIM Card", "strength": 5, "hours": 2},
        {"text": "Muddy Boot Prints (Size 11)", "strength": 4, "hours": 3},
        {"text": "Forged Customs Bill of Lading", "strength": 6, "hours": 2}
    ],
    104: [
        {"text": "Warehouse Shipping Manifest", "strength": 8, "hours": 3},
        {"text": "GPS Tracker Ping at Docks", "strength": 7, "hours": 2},
        {"text": "Security Gate Pass Card", "strength": 4, "hours": 1}
    ]
}

DEMO_CONNECTIONS = [
    ("Marcus Blackwood", "Elena Vance"),
    ("Marcus Blackwood", "Arthur Pendelton"),
    ("Elena Vance", "Victor Chen"),
    ("Victor Chen", "Sophia Laurent"),
    ("Sophia Laurent", "Dmitri Volkov"),
    ("Dmitri Volkov", "Maya Lin"),
    ("Maya Lin", "Marcus Blackwood")
]

DEMO_HIERARCHY = {
    "root": {"case_id": 101, "suspect_name": "Marcus Blackwood"},
    "children": [
        {"parent_id": 101, "case_id": 102, "suspect_name": "Elena Vance", "side": "left"},
        {"parent_id": 101, "case_id": 104, "suspect_name": "Sophia Laurent", "side": "right"},
        {"parent_id": 102, "case_id": 103, "suspect_name": "Victor Chen", "side": "left"},
        {"parent_id": 102, "case_id": 107, "suspect_name": "Arthur Pendelton", "side": "right"},
        {"parent_id": 104, "case_id": 105, "suspect_name": "Dmitri Volkov", "side": "left"},
        {"parent_id": 104, "case_id": 106, "suspect_name": "Maya Lin", "side": "right"}
    ]
}

DEMO_ALIBIS = [
    {"name": "Marcus Blackwood", "location": "Office", "with": "Elena Vance"},
    {"name": "Elena Vance", "location": "Office", "with": "Marcus Blackwood"},
    {"name": "Victor Chen", "location": "Home", "with": ""},
    {"name": "Sophia Laurent", "location": "Bar", "with": "Victor Chen"},
    {"name": "Dmitri Volkov", "location": "Gym", "with": ""}
]
