#!/bin/bash
gunicorn bot_whatsapp_ia:app --bind 0.0.0.0:${PORT:-5000}
