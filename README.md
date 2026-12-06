# Part 4 - Web Application & User Interface
Run: `pip install flask` then `python app.py` and open http://127.0.0.1:5000

Pages: Home (/), Report lost (/report/lost), Report found (/report/found),
Possible matches (/matches/<kind>/<id>), Status dashboard (/dashboard), Ownership verification (/verify/<lost>/<found>).

## Connecting to teammates' work
Edit only `services.py`. If `database.py` and `matching.py` exist next to `app.py`, they are used
automatically; otherwise an in-memory demo stand-in runs. The function contract is at the top of `services.py`.
