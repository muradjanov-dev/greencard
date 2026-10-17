from aiogram.fsm.state import State, StatesGroup


class Form(StatesGroup):
    filling = State()
    review = State()
    edit_pick = State()
    receipt = State()
