from pydantic import BaseModel, Field
from datetime import date,time
from typing import Literal
class Login(BaseModel):
 email:str=Field(min_length=3,max_length=120);password:str=Field(min_length=1,max_length=128)
class Chat(BaseModel):
 question:str=Field(min_length=2,max_length=4000);document:str='';thread:str=Field(default='main',max_length=80)
class ChatResponse(BaseModel):
 status:str;answer:str;sources:list[dict]=[];method:str;tool:str|None=None;data:dict|None=None;query:str|None=None;action:str|None=None;id:int|None=None
class Event(BaseModel):
 title:str=Field(min_length=2,max_length=100);date:date;time:time;kind:Literal['Meeting','Training','Deadline','Delivery','Personal']='Meeting';notes:str=Field(default='',max_length=250);scope:Literal['personal','facility']='personal'
class Task(BaseModel):title:str=Field(min_length=2,max_length=120)
class Feedback(BaseModel):rating:int=Field(ge=1,le=5);comment:str=Field(default='',max_length=400)
class UserCreate(BaseModel):
 name:str=Field(min_length=2,max_length=80);email:str=Field(min_length=4,max_length=120);role:Literal['admin','worker','operations'];password:str=Field(min_length=10,max_length=128)

class PublicChat(Chat):
 previous_question:str=Field(default="",max_length=1500)
