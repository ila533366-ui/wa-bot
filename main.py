from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import requests

app = FastAPI()
scheduler = BackgroundScheduler()
scheduler.start()

ID_INSTANCE = "710722864927"
API_TOKEN = "18e5ec65880d4dbc8846f60ba27fccd9ed2100e391994841ba"
HOST = "7107" + ".api." + "greenapi.com"
URL = f"https://{HOST}/waInstance{ID_INSTANCE}/sendMessage/{API_TOKEN}"



class Booking(BaseModel):
  phone: str
  date_time: str
  master: str
  service: str


def send_wa(phone: str, text: str):
  clean_phone = "".join(filter(str.isdigit, phone))
  if clean_phone.startswith("8"):
    clean_phone = "7" + clean_phone[1:]
  payload = {"chatId": f"{clean_phone}@c.us", "message": text}
  requests.post(URL, json=payload)


@app.get("/", response_class=HTMLResponse)
def read_form():
  with open("index.html", "r", encoding="utf-8") as f:
    return f.read()


@app.post("/book")
def create_booking(data: Booking):
  msg_confirm = (
      f"ММС | Ваша запись оформлена\n\nДата и время: {data.date_time}\nМастер:"
      f" {data.master}\nУслуга: {data.service}\n\nДо встречи!"
  )
  send_wa(data.phone, msg_confirm)

  now = datetime.now()
  msg_remind = (
      f"ММС | Напоминание о визите\n\nЖдем вас {data.date_time} к мастеру"
      f" {data.master}."
  )
  msg_review = (
      "Благодарим Вас за визит!\nОставьте отзыв на Яндекс Картах или 2ГИС."
  )

  scheduler.add_job(
      send_wa,
      "date",
      run_date=now + timedelta(minutes=1),
      args=[data.phone, msg_remind],
  )
  scheduler.add_job(
      send_wa,
      "date",
      run_date=now + timedelta(minutes=2),
      args=[data.phone, msg_review],
  )

  return {"status": "ok"}
