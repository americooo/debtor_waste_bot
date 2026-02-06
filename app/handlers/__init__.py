from .start import router as start_router
from .customers import router as customers_router
from .debts import router as debts_router
from .products import router as products_router
from .waste import router as waste_router
from .reports import router as reports_router
from .menu import router as menu_router  # ✅ yangi
from .staff_menu import router as staff_router
from .admin_panel import router as admin_panel_router
from .staff_nav import router as staff_nav_router



all_routers = [
    start_router,
    menu_router,
    customers_router,
    debts_router,
    products_router,
    waste_router,
    reports_router,
    staff_router,   
    admin_panel_router,
    staff_nav_router,

]
