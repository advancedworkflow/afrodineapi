from enum import Enum

from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional, Literal, Dict, Any
from datetime import datetime, date
from decimal import Decimal


# -----------------------------
# TOKEN
# -----------------------------
class Token(BaseModel):
    access_token: str
    token_type: str


class ComplaintStatus(str, Enum):
    pending = "pending"
    resolved = "resolved"
    rejected = "rejected"

class ComplaintBase(BaseModel):
    user_id: int
    order_id: Optional[int] = None
    subject: str
    message: str

class ComplaintCreate(ComplaintBase):
    pass

class ComplaintUpdateStatus(BaseModel):
    status: ComplaintStatus

class ComplaintRead(BaseModel):
    id: int
    user_id: int
    order_id: Optional[int]
    subject: str
    message: str
    status: ComplaintStatus
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True


class AdminUpdate(BaseModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    is_superadmin: Optional[bool] = None


class TokenData(BaseModel):
    email: Optional[str] = None


# -----------------------------
# FAVORIS
# -----------------------------
class FavorisBase(BaseModel):
    favorited_object_id: int
    favorited_object_type: Literal["dish", "restaurant"]


class FavorisCreate(FavorisBase):
    pass


class FavorisRead(FavorisBase):
    id: int
    user_id: int
    favorited_object: Optional['DishSummary'] | Optional['RestaurantSummary'] = None

    class Config:
        from_attributes = True


# -----------------------------
# SUMMARY SCHEMAS FOR FAVORITES
# -----------------------------
class DishSummary(BaseModel):
    id: int
    name: str
    price: float
    description: Optional[str]
    dish_image_url: str

    class Config:
        from_attributes = True


class RestaurantSummary(BaseModel):
    id: int
    name: str
    address: str
    city: str
    description: Optional[str]
    rating: Optional[float] = 0.0
    review_count: Optional[int] = 0
    price_range: Optional[str] = "$$"
    cuisine_type: Optional[str]
    is_open: Optional[bool] = True

    class Config:
        from_attributes = True

# -----------------------------
# USER
# -----------------------------


class UserBase(BaseModel):
    email: EmailStr
    profile_type: Literal["client", "restaurant"]


class UserCreate(UserBase):
    password: str


class ClientCreate(UserCreate):
    profile_type: Literal["client"] = "client"
    first_name: str
    last_name: str
    phone: Optional[str] = None
    birth_date: Optional[date] = None
    address: Optional[str] = None


class RestaurantUserCreate(UserCreate):
    profile_type: Literal["restaurant"] = "restaurant"
    name: str
    address: str
    phone: str
    city: str
    description: Optional[str] = None
    cuisine_type: Optional[str] = None


class UserRead(UserBase):
    id: int

    class Config:
        from_attributes = True

class ProfilClientOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    phone: Optional[str]
    birth_date: Optional[date]
    address: Optional[str]

    class Config:
        from_attributes = True


class RestaurantProfileOut(BaseModel):
    id: int
    bio: Optional[str]
    opening_hours: Optional[str]
    facebook_link: Optional[str]
    instagram_link: Optional[str]
    banner_image_url: Optional[str]
    logo_url: Optional[str]

    class Config:
        from_attributes = True


class ProfilClientUpdate(BaseModel):
    first_name: Optional[str]
    last_name: Optional[str]
    phone: Optional[str]
    birth_date: Optional[date]
    address: Optional[str]


class RestaurantProfileUpdate(BaseModel):
    bio: Optional[str]
    opening_hours: Optional[str]
    facebook_link: Optional[str]
    instagram_link: Optional[str]
    banner_image_url: Optional[str]
    logo_url: Optional[str]

# -----------------------------
# ADMIN
# -----------------------------
class AdminBase(BaseModel):
    email: EmailStr


class AdminCreate(AdminBase):
    password: str


class AdminRead(AdminBase):
    id: int
    is_superadmin: bool

    class Config:
        from_attributes = True

class AdminLogin(BaseModel):
    email: EmailStr
    password: str

# -----------------------------
# RESTAURANT AUTH SCHEMAS
# -----------------------------
class RestaurantAuthBase(BaseModel):
    email: EmailStr
    name: str
    address: str
    phone: str
    cuisine_type: Optional[str] = None
    description: Optional[str] = None

class RestaurantCreate(RestaurantAuthBase):
    password: str

class RestaurantRead(RestaurantAuthBase):
    id: int
    user_id: int
    rating: float = 0.0
    delivery_fee: float = 0.0
    minimum_order: float = 0.0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    balance_pending: float = 0.0
    balance_available: float = 0.0
    commission_rate: float = 0.10

    class Config:
        from_attributes = True

class RestaurantLogin(BaseModel):
    email: EmailStr
    password: str

# -----------------------------
# CLIENT REVIEWS (COMMENTS)
# -----------------------------
class CommentBase(BaseModel):
    rating: int  # 1-5 stars
    content: Optional[str]


class CommentCreate(CommentBase):
    dish_id: int


class CommentRead(CommentBase):
    id: int
    user_id: int
    dish_id: int
    created_at: datetime
    updated_at: datetime
    user: Optional['UserRead']
    dish: Optional['DishRead']

    class Config:
        from_attributes = True


class CommentUpdate(BaseModel):
    rating: Optional[int]
    content: Optional[str]


# -----------------------------
# CLIENT REVIEWS (NEW SYSTEM)
# -----------------------------
class ClientReviewBase(BaseModel):
    review_type: str  # 'dish' or 'restaurant'
    reviewed_object_id: int
    rating: int  # 1-5 stars
    comment: Optional[str]


class ClientReviewCreate(ClientReviewBase):
    pass


class ClientReviewRead(ClientReviewBase):
    id: int
    client_profile_id: int
    created_at: datetime
    updated_at: datetime
    client_profile: Optional['ProfilClientRead']

    class Config:
        from_attributes = True


class ClientReviewPublic(ClientReviewBase):
    id: int
    client_profile_id: int
    created_at: datetime
    updated_at: datetime
    client_profile: Optional['ProfilClientRead']
    user_name: Optional[str] = None  # Computed field for display

    class Config:
        from_attributes = True


class ClientReviewUpdate(BaseModel):
    rating: Optional[int]
    comment: Optional[str]


# -----------------------------
# CLIENT PROFILE
# -----------------------------

class ProfilClientBase(BaseModel):
    first_name: str
    last_name: str
    phone: Optional[str]
    birth_date: Optional[date]
    address: Optional[str]


class ProfilClientCreate(ProfilClientBase):
    pass


class ProfilClientRead(ProfilClientBase):
    id: int

    class Config:
        from_attributes = True

# -----------------------------
# RESTAURANT PROFILE
# -----------------------------
class RestaurantProfileBase(BaseModel):
    bio: Optional[str]
    opening_hours: Optional[str]
    facebook_link: Optional[str]
    instagram_link: Optional[str]
    banner_image_url: Optional[str]
    logo_url: Optional[str]


class RestaurantProfileCreate(RestaurantProfileBase):
    pass

class RestaurantProfileRead(RestaurantProfileBase):
    id: int

    class Config:
        from_attributes = True

# -----------------------------
# RESTAURANT
# -----------------------------
class RestaurantBase(BaseModel):
    name: str
    address: str
    phone: str
    city: str
    description: Optional[str]
    rating: Optional[float] = 0.0
    review_count: Optional[int] = 0
    price_range: Optional[str] = "$$"
    cuisine_type: Optional[str]
    is_open: Optional[bool] = True


class RestaurantCreate(RestaurantBase):
    pass


class RestaurantRead(RestaurantBase):
    id: int
    user_id: int
    profile: Optional[RestaurantProfileRead]
    images: Optional[List['RestaurantImageRead']] = []
    hours: Optional[List['RestaurantHoursRead']] = []
    reviews: Optional[List['ReviewRead']] = []

    class Config:
        from_attributes = True


class RestaurantUpdate(BaseModel):
    name: Optional[str]
    address: Optional[str]
    phone: Optional[str]
    city: Optional[str]
    description: Optional[str]
    rating: Optional[float]
    review_count: Optional[int]
    price_range: Optional[str]
    cuisine_type: Optional[str]
    is_open: Optional[bool]


# -----------------------------
# RESTAURANT IMAGES
# -----------------------------
class RestaurantImageBase(BaseModel):
    image_url: str
    image_type: str = "gallery"
    is_primary: bool = False


class RestaurantImageCreate(RestaurantImageBase):
    restaurant_id: int


class RestaurantImageRead(RestaurantImageBase):
    id: int
    restaurant_id: int
    created_at: datetime

    class Config:
        from_attributes = True


# -----------------------------
# RESTAURANT HOURS
# -----------------------------
class RestaurantHoursBase(BaseModel):
    day_of_week: int  # 0=Monday, 6=Sunday
    open_time: Optional[str]
    close_time: Optional[str]
    is_closed: bool = False


class RestaurantHoursCreate(RestaurantHoursBase):
    restaurant_id: int


class RestaurantHoursRead(RestaurantHoursBase):
    id: int
    restaurant_id: int

    class Config:
        from_attributes = True


class RestaurantHoursUpdate(BaseModel):
    day_of_week: Optional[int] = None  # 0=Monday, 6=Sunday
    open_time: Optional[str] = None
    close_time: Optional[str] = None
    is_closed: Optional[bool] = None


# -----------------------------
# REVIEWS
# -----------------------------
class ReviewBase(BaseModel):
    rating: int  # 1-5 stars
    comment: Optional[str]


class ReviewCreate(ReviewBase):
    restaurant_id: int


class ReviewRead(ReviewBase):
    id: int
    user_id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime
    user: Optional['UserRead']

    class Config:
        from_attributes = True


class ReviewUpdate(BaseModel):
    rating: Optional[int]
    comment: Optional[str]


# -----------------------------
# DISH CATEGORY
# -----------------------------

class DishCategoryBase(BaseModel):
    name: str


class DishCategoryCreate(DishCategoryBase):
    pass


class DishCategoryRead(DishCategoryBase):
    id: int

    class Config:
        from_attributes = True


class DishCategoryUpdate(DishCategoryBase):
    name: str


# -----------------------------
# DISH
# -----------------------------


class DishBase(BaseModel):
    name: str
    description: Optional[str]
    price: float


class DishCreate(DishBase):
    restaurant_id: int
    dish_image_url: str
    menu_id: Optional[int] = None
    category_id: Optional[int] = None

class DishRead(DishBase):
    id: int
    restaurant_id: int
    category: Optional[DishCategoryRead]
    dish_image_url: str

    class Config:
        from_attributes = True


class DishOut(BaseModel):
    id: int
    name: str
    price: float
    description: str
    dish_image_url: str

    class Config:
        from_attributes = True

class DishUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]
    price: Optional[float]


###### MENU #################




class MenuRead(BaseModel):
    id: int
    name: str
    description: str | None

    class Config:
        from_attributes = True


class MenuCreate(BaseModel):
    name: str
    description: str | None = None


class MenuDishAdd(BaseModel):
    dish_id: int


class MenuDishRemove(BaseModel):
    dish_id: int


class MenuDishBulkAdd(BaseModel):
    dish_ids: List[int]


class MenuDishBulkRemove(BaseModel):
    dish_ids: List[int]


class MenuStatistics(BaseModel):
    menu_id: int
    menu_name: str
    total_dishes: int
    total_price: float
    average_price: float
    category_distribution: Dict[str, int]

    class Config:
        from_attributes = True


class MenuWithDishes(MenuRead):
    dishes: List['DishRead'] = []

    class Config:
        from_attributes = True


# -----------------------------
# SUPPLEMENT
# -----------------------------

class SupplementBase(BaseModel):
    name: str
    price: float


class SupplementCreate(SupplementBase):
    dish_id: int


class SupplementUpdate(BaseModel):
    name: Optional[str] = None
    price: Optional[float] = None


class SupplementRead(SupplementBase):
    id: int
    dish_id: int

    class Config:
        from_attributes = True

# -----------------------------
# ORDER ITEM SUPPLEMENT
# -----------------------------

class OrderItemSupplementBase(BaseModel):
    supplement_id: int
    quantity: int = 1


class OrderItemSupplementCreate(OrderItemSupplementBase):
    pass


class OrderItemSupplementRead(OrderItemSupplementBase):
    id: int
    order_item_id: int
    unit_price: float
    total_price: float
    supplement_name: str

    class Config:
        from_attributes = True


# -----------------------------
# ORDER ITEM
# -----------------------------


class OrderItemBase(BaseModel):
    dish_id: int
    quantity: int = 1
    supplements: Optional[List[OrderItemSupplementCreate]] = []


class OrderItemCreate(OrderItemBase):
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None


class OrderItemRead(OrderItemBase):
    id: int
    order_id: int
    unit_price: float
    total_price: float
    supplements: List[OrderItemSupplementRead] = []

    class Config:
        from_attributes = True


# -----------------------------
# ORDER
# -----------------------------
class OrderBase(BaseModel):
    address: str
    phone: str
    email: EmailStr
    items: List[OrderItemCreate]


class OrderCreate(OrderBase):
    paid: bool = False
    status: str = "pending"

class OrderRead(OrderBase):
    id: int
    customer_id: Optional[int]
    paid: bool
    status: str
    created: datetime
    updated: datetime
    stripe_payment_intent_id: Optional[str]
    paid_at: Optional[datetime]
    paid_amount: Optional[float]
    paid_currency: Optional[str]
    items: List[OrderItemRead]
    
    class Config:
        from_attributes = True

class OrderUpdate(BaseModel):
    status: Optional[str] = None
    paid: Optional[bool] = None
    paid_at: Optional[datetime] = None
    paid_amount: Optional[float] = None

class OrderWithStripeSecret(OrderRead):
    stripe_client_secret: Optional[str] = None

# -----------------------------
# PAYMENT
# -----------------------------


class PaymentBase(BaseModel):
    amount: float
    status: str


class PaymentCreate(PaymentBase):
    order_id: int


class PaymentRead(PaymentBase):
    id: int
    order_id: int
    paid_at: Optional[datetime]

    class Config:
        from_attributes = True

# -----------------------------
# WALLET SYSTEM SCHEMAS
# -----------------------------
class WalletBase(BaseModel):
    balance: float = 0.0
    stripe_account_id: Optional[str] = None


class WalletCreate(WalletBase):
    restaurant_id: int


class WalletRead(WalletBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WalletTransactionBase(BaseModel):
    amount: float
    type: str  # 'credit', 'debit', 'withdrawal'
    description: Optional[str] = None
    stripe_payment_intent_id: Optional[str] = None


class WalletTransactionCreate(WalletTransactionBase):
    wallet_id: int
    order_id: Optional[int] = None


class WalletTransactionRead(WalletTransactionBase):
    id: int
    wallet_id: int
    order_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


# -----------------------------
# STRIPE PAYMENT SCHEMAS
# -----------------------------
class StripePaymentBase(BaseModel):
    amount: float
    currency: str = "eur"
    status: str = "pending"
    customer_email: Optional[str] = None


class StripePaymentCreate(StripePaymentBase):
    order_id: int
    payment_intent_id: str


class StripePaymentRead(StripePaymentBase):
    id: int
    order_id: int
    payment_intent_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StripePaymentUpdate(BaseModel):
    status: Optional[str] = None
    customer_email: Optional[str] = None


# -----------------------------
# PAYMENT INTENT SCHEMAS
# -----------------------------
class PaymentIntentCreate(BaseModel):
    amount: float
    currency: str = "eur"
    customer_email: Optional[str] = None
    order_id: Optional[int] = None


class PaymentIntentResponse(BaseModel):
    client_secret: str
    payment_intent_id: str
    amount: float
    currency: str

# -----------------------------
# STRIPE CONNECT SCHEMAS
# -----------------------------
class StripeConnectAccountBase(BaseModel):
    account_type: str = "express"  # standard, express, custom


class StripeConnectAccountCreate(StripeConnectAccountBase):
    restaurant_id: int


class StripeConnectAccountRead(StripeConnectAccountBase):
    id: int
    restaurant_id: int
    stripe_account_id: Optional[str] = None
    status: str
    charges_enabled: bool
    payouts_enabled: bool
    details_submitted: bool
    payment_method: str
    paypal_email: Optional[str] = None
    bank_account: Optional[Dict[str, Any]] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StripeConnectAccountUpdate(BaseModel):
    status: Optional[str] = None
    charges_enabled: Optional[bool] = None
    payouts_enabled: Optional[bool] = None
    details_submitted: Optional[bool] = None
    payment_method: Optional[str] = None
    paypal_email: Optional[str] = None
    bank_account: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class PayPalAccountCreate(BaseModel):
    restaurant_id: int
    paypal_email: str


class BankAccountCreate(BaseModel):
    restaurant_id: int
    account_holder: str
    account_number: str
    bank_name: str
    iban: Optional[str] = None
    swift_code: Optional[str] = None


class BankAccountRead(BaseModel):
    id: int
    restaurant_id: int
    account_holder: str
    account_number: str
    bank_name: str
    iban: Optional[str] = None
    swift_code: Optional[str] = None
    is_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class StripeConnectTransferBase(BaseModel):
    restaurant_id: int
    stripe_transfer_id: str
    amount: float
    currency: str = "eur"
    status: str
    transfer_type: str
    description: Optional[str] = None

class StripeConnectTransferCreate(StripeConnectTransferBase):
    pass

class StripeConnectTransferRead(StripeConnectTransferBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class StripeConnectTransferUpdate(BaseModel):
    status: Optional[str] = None
    description: Optional[str] = None


class StripeConnectPayoutBase(BaseModel):
    restaurant_id: int
    stripe_payout_id: str
    amount: float
    currency: str = "eur"
    status: str
    bank_account: Optional[str] = None
    arrival_date: Optional[datetime] = None

class StripeConnectPayoutCreate(StripeConnectPayoutBase):
    pass

class StripeConnectPayoutRead(StripeConnectPayoutBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class StripeConnectPayoutUpdate(BaseModel):
    status: Optional[str] = None
    arrival_date: Optional[datetime] = None


class ConnectAccountLinkCreate(BaseModel):
    restaurant_id: int
    refresh_url: str
    return_url: str


class ConnectAccountLinkResponse(BaseModel):
    url: str
    expires_at: int


# -----------------------------
# WITHDRAWAL REQUEST
# -----------------------------

class WithdrawalRequest(BaseModel):
    amount: float
    reason: str = "Retrait de fonds"


# -----------------------------
# RESTAURANT DASHBOARD
# -----------------------------

class RestaurantDashboardResponse(BaseModel):
    restaurant: RestaurantRead
    wallet: WalletRead
    connect_account: Optional[StripeConnectAccountRead]
    earnings: Dict[str, Dict[str, Any]]
    recent_orders: List[OrderRead]
    recent_transfers: List[StripeConnectTransferRead]


# -----------------------------
# EARNINGS STATISTICS
# -----------------------------

class EarningsStatistics(BaseModel):
    total_earnings: float
    total_fees: float
    net_earnings: float
    total_transfers: int
    period_days: int


# -----------------------------
# WEBHOOK RESPONSE
# -----------------------------

class WebhookResponse(BaseModel):
    status: str
    message: Optional[str] = None
    order_id: Optional[int] = None
    payment_intent_id: Optional[str] = None
    transfer_id: Optional[str] = None
    account_id: Optional[str] = None

### EMPLOYEE SCHEMAS ###
from enum import Enum
from typing import Optional, Dict, Any
from datetime import date, datetime

class EmployeeRoleEnum(str, Enum):
    MANAGER = "manager"
    KITCHEN = "kitchen"
    SERVICE = "service"
    CASHIER = "cashier"
    DELIVERY = "delivery"
    STAFF = "staff"

class EmployeeBase(BaseModel):
    email: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    role: EmployeeRoleEnum
    hire_date: date
    salary: Optional[float] = None
    permissions: Optional[Dict[str, Any]] = {}

class EmployeeCreate(EmployeeBase):
    password: str
    restaurant_id: int

class EmployeeUpdate(BaseModel):
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[EmployeeRoleEnum] = None
    hire_date: Optional[date] = None
    salary: Optional[float] = None
    permissions: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

class EmployeeRead(EmployeeBase):
    id: int
    restaurant_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True

class EmployeeLogin(BaseModel):
    email: str
    password: str

class EmployeeToken(BaseModel):
    access_token: str
    token_type: str
    employee: EmployeeRead

class EmployeeOrderActivityBase(BaseModel):
    action: str
    details: Optional[Dict[str, Any]] = None

class EmployeeOrderActivityCreate(EmployeeOrderActivityBase):
    employee_id: int
    order_id: int

class EmployeeOrderActivityRead(EmployeeOrderActivityBase):
    id: int
    employee_id: int
    order_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class EmployeePermissionUpdate(BaseModel):
    permissions: Dict[str, bool]

class EmployeeDashboardStats(BaseModel):
    total_employees: int
    active_employees: int
    employees_by_role: Dict[str, int]
    recent_activities: list[EmployeeOrderActivityRead]


# Nouveaux schémas pour la gestion des paiements Stripe

class StripeTransactionBase(BaseModel):
    order_id: int
    stripe_payment_intent_id: Optional[str] = None
    stripe_charge_id: Optional[str] = None
    amount: float
    currency: str = "eur"
    status: str
    transaction_type: str
    customer_email: Optional[str] = None

class StripeTransactionCreate(StripeTransactionBase):
    pass

class StripeTransactionRead(StripeTransactionBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class StripeTransactionUpdate(BaseModel):
    status: Optional[str] = None
    amount: Optional[float] = None


class RestaurantBalanceBase(BaseModel):
    restaurant_id: int
    order_id: int
    amount: float
    commission: float
    total_order_amount: float
    balance_type: str

class RestaurantBalanceCreate(RestaurantBalanceBase):
    pass

class RestaurantBalanceRead(RestaurantBalanceBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class RestaurantBalanceUpdate(BaseModel):
    balance_type: Optional[str] = None
    amount: Optional[float] = None


class StripeConnectTransferBase(BaseModel):
    restaurant_id: int
    stripe_transfer_id: str
    amount: float
    currency: str = "eur"
    status: str
    transfer_type: str
    description: Optional[str] = None

class StripeConnectTransferCreate(StripeConnectTransferBase):
    pass

class StripeConnectTransferRead(StripeConnectTransferBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class StripeConnectTransferUpdate(BaseModel):
    status: Optional[str] = None
    description: Optional[str] = None


class StripeConnectPayoutBase(BaseModel):
    restaurant_id: int
    stripe_payout_id: str
    amount: float
    currency: str = "eur"
    status: str
    bank_account: Optional[str] = None
    arrival_date: Optional[datetime] = None

class StripeConnectPayoutCreate(StripeConnectPayoutBase):
    pass

class StripeConnectPayoutRead(StripeConnectPayoutBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class StripeConnectPayoutUpdate(BaseModel):
    status: Optional[str] = None
    arrival_date: Optional[datetime] = None


# Schémas pour la gestion des restaurants

class RestaurantBase(BaseModel):
    name: str
    description: Optional[str] = None
    address: str
    phone: str
    email: Optional[str] = None
    cuisine_type: Optional[str] = None
    delivery_fee: float = 0.0
    minimum_order: float = 0.0
    is_active: bool = True

class RestaurantCreate(RestaurantBase):
    user_id: int

class RestaurantRead(RestaurantBase):
    id: int
    rating: float
    created_at: datetime
    updated_at: datetime
    balance_pending: float
    balance_available: float
    commission_rate: float
    
    class Config:
        from_attributes = True

class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    cuisine_type: Optional[str] = None
    delivery_fee: Optional[float] = None
    minimum_order: Optional[float] = None
    is_active: Optional[bool] = None


# Schémas pour le service de paiement complet
class CompletePaymentRequest(BaseModel):
    user_id: Optional[int] = None  # Permettre les utilisateurs invités
    restaurant_id: int
    order_data: Dict[str, Any]
    payment_method_data: Dict[str, Any]
    delivery_data: Dict[str, Any]

class PaymentStatusResponse(BaseModel):
    stripe_status: str
    amount: float
    currency: str
    order_id: Optional[int] = None
    restaurant_id: Optional[int] = None
    commission_amount: Optional[float] = None
    restaurant_amount: Optional[float] = None
    error: Optional[str] = None

class CommissionResponse(BaseModel):
    id: int
    order_id: int
    restaurant_id: int
    order_amount: float
    commission_rate: float
    commission_amount: float
    restaurant_amount: float
    status: str
    created_at: datetime

class RestaurantEarningsResponse(BaseModel):
    total_earnings: float
    total_commission: float
    total_orders: int
    net_earnings: float
    commissions: List[CommissionResponse]

class UserPaymentHistoryResponse(BaseModel):
    payments: List[Dict[str, Any]]
    total_count: int


# -----------------------------
# RESTAURANT MANAGEMENT SCHEMAS
# -----------------------------

class RestaurantSettingsUpdate(BaseModel):
    basic_info: Optional[Dict[str, Any]] = None
    delivery_settings: Optional[Dict[str, Any]] = None
    hours: Optional[Dict[str, Any]] = None
    commission_rate: Optional[float] = None


# -----------------------------
# STRIPE CONNECT SCHEMAS
# -----------------------------


# -----------------------------
# CATERING SERVICE SCHEMAS
# -----------------------------

class CateringServiceBase(BaseModel):
    name: str
    description: Optional[str] = None
    price_per_person: Decimal = Field(..., ge=0)
    minimum_guests: int = Field(..., ge=1)
    maximum_guests: int = Field(..., ge=1)
    preparation_time: str = "24h"
    delivery_radius: int = Field(..., ge=1)  # en km
    is_active: bool = True
    image_url: Optional[str] = None

class CateringServiceCreate(CateringServiceBase):
    pass

class CateringServiceRead(CateringServiceBase):
    id: int
    restaurant_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CateringServiceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price_per_person: Optional[Decimal] = Field(None, ge=0)
    minimum_guests: Optional[int] = Field(None, ge=1)
    maximum_guests: Optional[int] = Field(None, ge=1)
    preparation_time: Optional[str] = None
    delivery_radius: Optional[int] = Field(None, ge=1)
    is_active: Optional[bool] = None
    image_url: Optional[str] = None


class CateringRequestBase(BaseModel):
    service_id: int
    client_name: str
    client_email: EmailStr
    client_phone: Optional[str] = None
    event_type: str
    event_date: datetime
    guest_count: int = Field(..., ge=1)
    location: str
    special_requirements: Optional[str] = None

class CateringRequestCreate(CateringRequestBase):
    pass

class CateringRequestRead(CateringRequestBase):
    id: int
    total_price: Decimal
    status: str = "pending"  # pending, confirmed, completed, cancelled
    payment_status: str = "pending"  # pending, paid, refunded
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class CateringRequestUpdate(BaseModel):
    status: Optional[str] = None
    payment_status: Optional[str] = None
    special_requirements: Optional[str] = None


class CateringMenuBase(BaseModel):
    name: str
    description: Optional[str] = None
    price_per_person: Decimal = Field(..., ge=0)
    is_active: bool = True

class CateringMenuCreate(CateringMenuBase):
    service_id: int

class CateringMenuRead(CateringMenuBase):
    id: int
    service_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class CateringMenuUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price_per_person: Optional[Decimal] = Field(None, ge=0)
    is_active: Optional[bool] = None


class CateringMenuItemBase(BaseModel):
    dish_name: str
    description: Optional[str] = None
    category: str  # entrée, plat, dessert, boisson
    allergens: Optional[List[str]] = None
    is_vegetarian: bool = False
    is_vegan: bool = False
    is_gluten_free: bool = False

class CateringMenuItemCreate(CateringMenuItemBase):
    pass

class CateringMenuItemRead(CateringMenuItemBase):
    id: int
    menu_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True



