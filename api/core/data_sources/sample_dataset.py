from datetime import time

SAMPLE_DATASET = [
    {
        "discipline": {
            "code": "CIC0001",
            "name": "Algoritmos e Programacao de Computadores",
            "department": "CIC",
        },
        "classes": [
            {
                "code": "A",
                "term": "2026.1",
                "professor": "Ana Paula Souza",
                "slots": [
                    {"day_of_week": 1, "start_time": time(8, 0), "end_time": time(10, 0)},
                    {"day_of_week": 3, "start_time": time(8, 0), "end_time": time(10, 0)},
                ],
            },
            {
                "code": "B",
                "term": "2026.1",
                "professor": "Carlos Mendes",
                "slots": [
                    {"day_of_week": 2, "start_time": time(10, 0), "end_time": time(12, 0)},
                    {"day_of_week": 4, "start_time": time(10, 0), "end_time": time(12, 0)},
                ],
            },
        ],
    },
    {
        "discipline": {"code": "MAT0001", "name": "Calculo 1", "department": "MAT"},
        "classes": [
            {
                "code": "A",
                "term": "2026.1",
                "professor": "Juliana Castro",
                "slots": [
                    {"day_of_week": 1, "start_time": time(10, 0), "end_time": time(12, 0)},
                    {"day_of_week": 3, "start_time": time(10, 0), "end_time": time(12, 0)},
                    {"day_of_week": 5, "start_time": time(10, 0), "end_time": time(12, 0)},
                ],
            }
        ],
    },
    {
        "discipline": {"code": "FIS0001", "name": "Fisica 1", "department": "FIS"},
        "classes": [
            {
                "code": "A",
                "term": "2026.1",
                "professor": "Roberto Lima",
                "slots": [
                    {"day_of_week": 2, "start_time": time(8, 0), "end_time": time(10, 0)},
                    {"day_of_week": 4, "start_time": time(8, 0), "end_time": time(10, 0)},
                ],
            }
        ],
    },
]