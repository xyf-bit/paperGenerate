=================== PYTHON 全栈速查手册（前端转行版） ===================

[01] 基础语法对照表 (JS vs Python)
---------------------------------------------------------------
变量：      let a = 10        ->   a = 10
常量：      const A = 10      ->   A = 10 (约定俗成)
布尔：      true / false      ->   True / False (首字母大写)
空值：      null / undefined  ->   None
打印：      console.log()     ->   print()
字符串模板： `Hello ${name}`  ->   f"Hello {name}"
类型注解：   : string (TS)     ->   : str

[02] 数据结构操作
---------------------------------------------------------------
列表：      [1, 2, 3]                写法相同
字典：      {key: value}           -> {"key": value} (键要加引号)
字典取值：   obj.key                -> dict["key"] (不能用点)
末尾添加：   arr.push(x)            -> list.append(x)
获取长度：   arr.length             -> len(list) (函数，不是属性)
删除末尾：   arr.pop()              -> list.pop() (相同)

[03] 控制流语法
---------------------------------------------------------------
if条件：     if (x > 0) { ... }      -> if x > 0:
else if：    else if                 -> elif
else：       else { ... }            -> else:
for循环：    for(let i of arr)       -> for i in list:
带下标循环： forEach((v,i)=>...)     -> for i, v in enumerate(list):

核心规则： 没有 { } 大括号。必须使用 : 冒号 和 4空格缩进 定义代码块。

[04] 函数定义
---------------------------------------------------------------
普通函数：   function fn() {}       -> def fn():
异步函数：   async function() {}    -> async def fn():
返回值：     return x               -> return x (相同)

[05] FastAPI 核心代码模板
---------------------------------------------------------------
[5.1] 路由与参数
@app.get("/user/{id}")
async def get_user(id: int):          # 自动将字符串转为 int
    return {"user_id": id}

[5.2] 请求体 (Pydantic 模型)
from pydantic import BaseModel

class LoginData(BaseModel):
    username: str
    password: str

@app.post("/login")
async def login(data: LoginData):
    # 自动校验 data 是否符合 LoginData 结构
    return {"msg": f"Welcome {data.username}"}

[5.3] 跨域 CORS 配置
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # 你的 Vue 地址
    allow_methods=["*"],
    allow_headers=["*"],
)

[5.4] 依赖注入 (获取数据库会话)
from sqlalchemy.orm import Session

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/items")
def read_items(db: Session = Depends(get_db)):
    # 在这里使用 db 查询
    pass

[06] SQLAlchemy ORM 数据库操作
---------------------------------------------------------------
[6.1] 定义模型
from sqlalchemy import Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    hashed_password = Column(String)

Base.metadata.create_all(bind=engine) # 生成表

[6.2] CRUD 核心代码
查询：    db.query(User).filter(User.id == 1).first()
添加：    db.add(new_user_obj)
提交：    db.commit()
刷新：    db.refresh(new_user_obj)  # 获取自增 ID

[07] 安全与鉴权 (JWT + Bcrypt)
---------------------------------------------------------------
[7.1] 密码哈希 (passlib)
from passlib.context import CryptContext
pwd = CryptContext(schemes=["bcrypt"])

hashed = pwd.hash("123456")          # 加密存储
ok = pwd.verify("123456", hashed)    # 返回 True/False

[7.2] JWT 操作 (python-jose)
from jose import jwt
import datetime

# 生成
token = jwt.encode(
    {"sub": username, "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=30)},
    "SECRET_KEY",
    algorithm="HS256"
)

# 验证
payload = jwt.decode(token, "SECRET_KEY", algorithms=["HS256"])

[7.3] 前端请求头 (Vue Axios)
headers: { 'Authorization': 'Bearer ' + token }

[08] 前端对接接口速查
---------------------------------------------------------------
GET 请求：     axios.get('http://localhost:8000/api/hello')
POST JSON：    axios.post(url, { username, password })
POST 表单：    axios.post(url, new FormData())
带 Token：     axios.get(url, { headers: { 'Authorization': 'Bearer ' + token } })

=================== 关键口诀记忆 ===================
1. 无括号，有冒号，缩进严格四空格。
2. 字典键，加引号，取值要用中括号。
3. True/False 首字大，None 代表没东西。
4. len() 函数 append() 法，JS 原型不一样。
5. Depends 依赖注入，BaseModel 定形状。
6. add 之后要 commit，hash 之后需 verify。

=====================================================