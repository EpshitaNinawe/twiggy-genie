from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

Diet = Literal["veg", "jain", "eggetarian", "nonveg"]
City = Literal["Mumbai", "Pune", "Delhi", "Hyderabad", "Chennai", "Bengaluru"]
Money = Annotated[int, Field(strict=True, ge=0, le=1000000)]
Qty = Annotated[int, Field(strict=True, ge=1, le=20)]
Spice = Annotated[int, Field(ge=0, le=5)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_max_length=300, allow_inf_nan=False)


class Limits(Input):
    diet: Diet | None = None
    allergens: list[str] = Field(default_factory=list, max_length=30)
    budget: Money | None = None
    max_eta: int | None = Field(None, ge=1, le=1440)

    @field_validator("allergens")
    @classmethod
    def clean(cls, a):
        if any(not x.strip() for x in a):
            raise ValueError("Empty allergen")
        return a


class Location(Input):
    lat: float | None = Field(None, ge=-90, le=90)
    lng: float | None = Field(None, ge=-180, le=180)

    @model_validator(mode="after")
    def pair(self):
        if (self.lat is None) != (self.lng is None):
            raise ValueError("Coordinates must be paired")
        return self


class ProfileData(Location):
    city: City
    address: str = Field("", max_length=240)
    diet: Diet
    allergens: list[str] = Field(default_factory=list, max_length=30)
    budget: Money | None = None
    spice: Spice | None = None
    clean = field_validator("allergens")(Limits.clean)


class Login(Input):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)


class Signup(Login):
    name: str = Field(min_length=1, max_length=50, pattern=r"\S")
    profile: ProfileData


class Search(Limits, Location):
    tags: list[str] = Field(default_factory=list, max_length=20)
    exclude: list[str] = Field(default_factory=list, max_length=30)
    target_price: Money | None = None
    query: str = ""
    cuisine: str = ""
    dish_name: str = ""
    restaurant_name: str = ""
    city: City | None = None
    min_rating: float = Field(0, ge=0, le=5)
    min_price: Money = 0
    max_price: Money | None = None
    spice_level: Spice | None = None
    min_spice: Spice = 0
    max_spice: Spice = 5
    quantity: Qty = 1
    sort: Literal["best", "price", "eta", "rating"] = "best"
    page: int = Field(1, ge=1)
    limit: int = Field(10, ge=1, le=25)
    courses: list[Literal["starter", "main", "dessert"]] = Field(default_factory=list, max_length=3)
    context: bool = False


class Edit(Limits):
    dish_id: str = ""
    quantity: Qty = 1
    operation: Literal[
        "add",
        "set",
        "remove",
        "replace",
        "clear",
        "increase",
        "decrease",
        "repeat",
        "restrict",
        "reset_empty",
    ] = "add"
    replace_id: str = ""
    version: int | None = None
    order_id: str = ""


class Place(Input):
    confirmation_id: str = Field(min_length=1)
    challenge: str | None = None


class Join(Input):
    invite: str


class Group(Input):
    budget: Money


class Timing(Input):
    due: int


class Chat(Input):
    chat_id: str | None = None
    chat_version: int | None = Field(None, ge=0)
    preview_ref: str | None = None
    language: Literal["auto", "en", "hi", "hinglish"] = "auto"
    message: str = Field(min_length=1, max_length=300)
    reset: bool = False


class FoodCard(BaseModel):
    model_config = ConfigDict(extra="allow")
    dish_id: str
    name: str
    price: int
    veg_type: str
    jain_friendly: bool
    allergens: list[str] | None
    spice_level: int
    prep_minutes: int
    rating: float
    eta: int
    available: bool
    restaurant_id: str
    restaurant: str
    cuisine: str
    restaurant_rating: float
    eligible: bool


class LineCard(FoodCard):
    quantity: int
    amount: int
    mine: bool
    owner: str


class RestaurantMatch(BaseModel):
    restaurant_id: str
    name: str
    rating: float
    cuisine: str
    matches: list[FoodCard]


class Result(BaseModel):
    model_config = ConfigDict(extra="allow")
    ok: bool
    code: str | None = None
    restaurants: list[RestaurantMatch] | None = None
    dishes: list[FoodCard] | None = None
    items: list[LineCard] | None = None
    expires: int | None = None
    additional_confirmation_required: bool | None = None
    challenge: str | None = None
    version: int | None = None
    address: str | None = None
    total: int | None = None
    eta: int | None = None
    confirmation_id: str | None = None
    order_id: str | None = None
    status: str | None = None
