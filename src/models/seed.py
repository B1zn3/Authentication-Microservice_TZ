import asyncio
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.database import async_session
from src.models.model import Users, Role, Permission

async def seed_initial_data():
    async with async_session() as db:
        admin_role = await db.execute(
            select(Role).where(Role.name == "admin").options(selectinload(Role.permissions))
        )
        admin_role = admin_role.scalar_one_or_none()
        if not admin_role:
            admin_role = Role(name="admin", description="Администратор системы")
            db.add(admin_role)
            await db.flush()
            await db.refresh(admin_role, ["permissions"])

        user_role = await db.execute(
            select(Role).where(Role.name == "user").options(selectinload(Role.permissions))
        )
        user_role = user_role.scalar_one_or_none()
        if not user_role:
            user_role = Role(name="user", description="Обычный пользователь")
            db.add(user_role)
            await db.flush()
            await db.refresh(user_role, ["permissions"])

        permission_names = [
            "read:profile_own",
            "update:profile_own",
            "delete:profile_own",
            "read:user",
            "update:user",
            "delete:user",
            "manage:roles",
            "manage:users",
            "manage:permissions"
        ]

        permissions = {}
        for perm_name in permission_names:
            perm = await db.execute(select(Permission).where(Permission.name == perm_name))
            perm = perm.scalar_one_or_none()
            if not perm:
                perm = Permission(name=perm_name, description=f"Разрешение {perm_name}")
                db.add(perm)
                await db.flush()
            permissions[perm_name] = perm

        admin_role.permissions = list(permissions.values())
        user_role.permissions = [
            permissions["read:profile_own"],
            permissions["update:profile_own"],
            permissions["delete:profile_own"],
        ]

        user = await db.execute(
            select(Users).where(Users.id == 1).options(selectinload(Users.roles))
        )
        user = user.scalar_one_or_none()
        if user and admin_role not in user.roles:
            user.roles.append(admin_role)

        await db.commit()
        print("✅ Роли и разрешения успешно инициализированы.")

async def init_db():
    await seed_initial_data()

if __name__ == "__main__":
    asyncio.run(init_db())