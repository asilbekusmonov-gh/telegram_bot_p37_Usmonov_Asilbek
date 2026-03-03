import asyncio

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from models.vacancies import Vacancy

from config import settings

dp = Dispatcher(storage=MemoryStorage())


class Setting(StatesGroup):
    vacancy_name = State()
    salary = State()
    new_category = State()


@dp.message(CommandStart())
async def new_name(message: Message):
    await message.answer('Welcome, please click /add_vacancy to see categories, if there is no any categories, click /add_category')


@dp.message(Command('add_category'))
async def add_category(message: Message, state: FSMContext):
    await message.answer('Enter new category')
    await state.set_state(Setting.new_category)


@dp.message(Setting.new_category)
async def new_category_(message: Message, state: FSMContext):
    Vacancy.create(name=message.text)
    await state.update_data(new_category=message.text)
    await message.answer('New category added')


@dp.message(Command('add_vacancy'))
async def add_vacancy_(message: Message, state: FSMContext):
    ikm = InlineKeyboardBuilder()
    vacancy_ = Vacancy.get_all()
    for vac in vacancy_:
        ikm.row(InlineKeyboardButton(text=vac.name, callback_data=f'add_vacancy_btn'))
    await message.answer('Vacancies', reply_markup=ikm.as_markup())
    await message.answer('Please enter the job which exists in category')
    await state.set_state(Setting.vacancy_name)


@dp.message(Setting.vacancy_name)
async def handle_new_category(message: Message, state: FSMContext):
    vac = message.text.lower()
    categories = Vacancy.get_all()
    tr = True
    for category in categories:
        if vac.lower().strip() == category.name.lower():
            await state.update_data(vacancy_name=vac)
            tr = False
            await message.answer('Please enter salary')
            await state.set_state(Setting.salary)
    if tr:
        await message.answer('Wrong name! Try again')
        return


@dp.message(Setting.salary)
async def new_category(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer('Please enter digit number!')
        return
    elif int(message.text) < 500:
        await message.answer('Salary should be greater than 500 !')
        return
    else:
        await state.update_data(new_name=message.text)
        await message.answer('Vacancy accepted')
        await state.clear()

    await state.clear()

async def main() -> None:
    bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())


