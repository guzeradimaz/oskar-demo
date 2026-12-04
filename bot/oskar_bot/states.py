from aiogram.fsm.state import State, StatesGroup


class Client(StatesGroup):
    ask_master = State()


class Admin(StatesGroup):
    reply = State()
