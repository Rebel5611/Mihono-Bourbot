from typing import Optional
from sqlalchemy import *
from sqlalchemy.orm import *
from sqlalchemy.ext.associationproxy import association_proxy

base = declarative_base()

class Server(base):
    __tablename__ = "server"

    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    reporting_channel: Mapped[Optional[int]] = mapped_column(Integer)
    memes_channel: Mapped[Optional[int]] = mapped_column(Integer)
    server_name: Mapped[str] = mapped_column(String)
    webhook_url: Mapped[Optional[str]] = mapped_column(String)

    users: Mapped[list["User"]] = relationship("User", back_populates="server", cascade="all, delete-orphan")
    players: Mapped[list["Player"]] = relationship("Player", back_populates="server", cascade="all, delete-orphan")
    games: Mapped[list["Game"]] = relationship("Game", back_populates="server", cascade="all, delete-orphan")

class User(base):
    __tablename__ = "user"

    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id"], ["server.server_id"], ondelete="CASCADE"),
    )

    server: Mapped["Server"] = relationship("Server", foreign_keys=[server_id], back_populates="users")
    
    _alias_objects: Mapped[list["UserAlias"]] = relationship("UserAlias", back_populates="user", cascade="all, delete-orphan")
    aliases: list[str] = association_proxy(target_collection="_alias_objects", attr="archipelago_alias",
                                                             creator=lambda alias_text: UserAlias(archipelago_alias=alias_text))
    
class UserAlias(base):
    __tablename__ = "useralias"
    
    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    archipelago_alias: Mapped[str] = mapped_column(String, primary_key=True)
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id", "user_id"], ["user.server_id", "user.user_id"], ondelete="CASCADE"),
        Index("ix_user_alias_lookup", "server_id", "archipelago_alias")
    )
    
    user: Mapped["User"] = relationship("User", back_populates="_alias_objects")
    
class Player(base):
    __tablename__ = "player"
    
    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slot: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_name: Mapped[str] = mapped_column(String)
    archipelago_alias: Mapped[str] = mapped_column(String)
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id"], ["server.server_id"], ondelete="CASCADE"),
        Index("ix_player_server_alias", "server_id", "archipelago_alias")
    )
    
    server: Mapped["Server"] = relationship("Server", foreign_keys=[server_id], back_populates="players")
    received_items: Mapped[list["ReceivedItem"]] = relationship("ReceivedItem", back_populates="player", cascade="all, delete-orphan")
    bounties: Mapped[list["Bounty"]] = relationship("Bounty", back_populates="player", cascade="all, delete-orphan")
    
class Game(base):
    __tablename__ = "game"
    
    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_name: Mapped[str] = mapped_column(String, primary_key=True)
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id"], ["server.server_id"], ondelete="CASCADE"),
    )
    
    server: Mapped["Server"] = relationship("Server", foreign_keys=[server_id], back_populates="games")
    items: Mapped[list["Item"]] = relationship("Item", back_populates="game", cascade="all, delete-orphan")
    locations: Mapped[list["Location"]] = relationship("Location", back_populates="game", cascade="all, delete-orphan")

class Item(base):
    __tablename__ = "item"

    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_name: Mapped[str] = mapped_column(String, primary_key=True)
    item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    item_name: Mapped[str] = mapped_column(String)
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id", "game_name"], ["game.server_id", "game.game_name"], ondelete="CASCADE"),
        Index("ix_item_lookup", "server_id", "game_name", "item_name")
    )
    
    game: Mapped["Game"] = relationship("Game", foreign_keys=[server_id, game_name], back_populates="items")
    bounties: Mapped[list["Bounty"]] = relationship("Bounty", back_populates="item", viewonly=True)
    received_items: Mapped[list["ReceivedItem"]] = relationship("ReceivedItem", back_populates="item", viewonly=True)
    

class Location(base):
    __tablename__ = "location"

    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_name: Mapped[str] = mapped_column(String, primary_key=True)
    location_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_name: Mapped[str] = mapped_column(String)
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id", "game_name"], ["game.server_id", "game.game_name"], ondelete="CASCADE"),
    )
    
    game: Mapped["Game"] = relationship("Game", foreign_keys=[server_id, game_name], back_populates="locations")
    received_items: Mapped[list["ReceivedItem"]] = relationship("ReceivedItem", back_populates="location", viewonly=True)

class ReceivedItem(base):
    __tablename__ = "received_item"
    
    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sending_slot: Mapped[int] = mapped_column(Integer, primary_key=True)
    location_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rowid: Mapped[int] = mapped_column(Integer, system=True)
    receiving_slot: Mapped[int] = mapped_column(Integer)
    game_name: Mapped[str] = mapped_column(String)
    item_id: Mapped[int] = mapped_column(Integer)
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id", "sending_slot"], ["player.server_id", "player.slot"], ondelete="CASCADE"),
        ForeignKeyConstraint(["server_id", "receiving_slot"], ["player.server_id", "player.slot"], ondelete="CASCADE"),
        ForeignKeyConstraint(["server_id", "game_name", "item_id"], ["item.server_id", "item.game_name", "item.item_id"], ondelete="CASCADE"),
        ForeignKeyConstraint(["server_id", "game_name"], ["game.server_id", "game.game_name"], ondelete="CASCADE"),
        ForeignKeyConstraint(["server_id", "game_name", "location_id"], ["location.server_id", "location.game_name", "location.location_id"], ondelete="CASCADE"),
        Index("ix_received_item_lookup", "server_id", "game_name", "item_id")
    )
    
    sending_player: Mapped["Player"] = relationship("Player", foreign_keys=[server_id, sending_slot], back_populates="received_items")
    receiving_player: Mapped["Player"] = relationship("Player", foreign_keys=[server_id, receiving_slot], back_populates="received_items")
    item: Mapped["Item"] = relationship("Item", foreign_keys=[server_id, game_name, item_id], back_populates="received_items", viewonly=True)
    location: Mapped["Location"] = relationship("Location", foreign_keys=[server_id, game_name, location_id], back_populates="received_items", viewonly=True)

class Bounty(base):
    __tablename__ = "bounty"

    server_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slot: Mapped[int] = mapped_column(Integer, primary_key=True)
    item_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    game_name: Mapped[str] = mapped_column(String)
    quantity: Mapped[int] = mapped_column(Integer)
    notify_on_each: Mapped[bool] = mapped_column(Boolean)
    received_ids: Mapped[list[int]] = mapped_column(JSON, default=list)
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        ForeignKeyConstraint(["server_id", "slot"], ["player.server_id", "player.slot"], ondelete="CASCADE"),
        ForeignKeyConstraint(["server_id", "game_name", "item_id"], ["item.server_id", "item.game_name", "item.item_id"], ondelete="CASCADE")
    )
    
    player: Mapped["Player"] = relationship("Player", foreign_keys=[server_id, slot], back_populates="bounties", overlaps="bounties")
    item: Mapped["Item"] = relationship("Item", foreign_keys=[server_id, game_name, item_id], back_populates="bounties", overlaps="player,bounties")
    

def get_server(server_id: int) -> Server:
    server = session.get(Server, server_id)
    if not server:
        server = Server(server_id=server_id)
        session.add(server)
        session.commit()
    return server

def get_user(server_id: int, user_id: int) -> User:
    user = session.get(User, {"server_id": server_id, "user_id": user_id})
    if not user:
        user = User(server_id=server_id, user_id=user_id)
        session.add(user)
        session.commit()
    return user

def get_players_by_user(user: User) -> list[Player]:
    return session.query(Player).filter(
        Player.server_id == user.server_id,
        Player.archipelago_alias.in_(user.aliases)).all()
        
def get_users_by_player(player: Player) -> list[User]:
    return session.query(User).join(
        UserAlias, (User.server_id == UserAlias.server_id) & (User.user_id == UserAlias.user_id)).filter(
        UserAlias.server_id == player.server_id,
        UserAlias.archipelago_alias == player.archipelago_alias).all()

def create_player(server_id: int, slot: int, archipelago_alias: str, game_name: str) -> Player:
    player = Player(server_id=server_id, slot=slot, archipelago_alias=archipelago_alias, game_name=game_name)
    session.add(player)
    session.commit()
    return player
def get_player(server_id: int, slot: int) -> Player:
    return session.get(Player, {"server_id": server_id, "slot": slot})

def get_player_by_alias(server_id: int, archipelago_alias: str) -> Player:
    return session.query(Player).filter_by(server_id=server_id, archipelago_alias=archipelago_alias).first()

def create_received_item(server_id: int, sending_slot: int, receiving_slot: int, game_name: str, item_id: int, location_id: int) -> ReceivedItem:
    if not has_received_item(server_id, slot, location_id):
        received_item = ReceivedItem(server_id=server_id, sending_slot=sending_slot, receiving_slot=receiving_slot, game_name=game_name, item_id=item_id, location_id=location_id)
        session.add(received_item)
        session.commit()
    return received_item
    
def has_received_item(server_id: int, sending_slot: int, location_id: int) -> bool:
    if session.get(ReceivedItem, {"server_id": server_id, "sending_slot": sending_slot, "location_id": location_id}):
        return True
    return False

def get_game(server_id: int, game_name: int) -> Game:
    return session.get(Game, {"server_id": server_id, "game_name": game_name})

def get_item(server_id: int, game_name: str, item_id: int) -> Item:
    return session.get(Item, {"server_id": server_id, "game_name": game_name, "item_id": item_id})

def get_location(server_id: int, game_name: str, location_id: int) -> Location:
    return session.get(Location, {"server_id": server_id, "game_name": game_name, "location_id": location_id})

def get_item_by_name(player: Player, item_name: str) -> Item:
    return session.query(Item).filter_by(server_id=player.server_id, game_name=player.game_name, item_name=item_name).first()

def create_bounty(player: Player, item: Item, quantity: int=1, notify_on_each: bool=True) -> Bounty:
    bounty = Bounty(server_id=player.server_id, slot=player.slot, item_id=item.item_id, game_name=player.game_name, quantity=quantity, notify_on_each=notify_on_each)
    session.add(bounty)
    session.commit()
    return bounty
    
def get_bounty(player: Player, item: Item) -> Bounty:
    return session.get(Bounty, {"server_id": player.server_id, "slot": player.slot, "item_id": item.item_id})

def set_game_items_and_locations(server_id: int, game_name: str, items: dict[str, int], locations: dict[str, int]):
    game = session.get(Game, {"server_id": server_id, "game_name": game_name})
    if not game:
        server = session.get(Server, {"server_id": server_id})
        game = Game(server_id=server_id, game_name=game_name)
        server.games.append(game)
        
    session.execute(
        delete(Item).where(
            Item.server_id == server_id,
            Item.game_name == game_name
        )
    )
    session.execute(
        delete(Location).where(
            Location.server_id == server_id,
            Location.game_name == game_name
        )
    )
    
    if items:
        session.execute(
            insert(Item),
            [{"server_id": server_id, "game_name": game_name, "item_id": id, "item_name": name} for name, id in items.items()]
        )

    if locations:
        session.execute(
            insert(Location),
            [{"server_id": server_id, "game_name": game_name, "location_id": id, "location_name": name} for name, id in locations.items()]
        )
        
    session.expire(game, ['locations', 'items'])
    session.commit()
        
def commit():
    session.commit()

engine = create_engine("sqlite:///bot_data.db")
session = Session(engine)
base.metadata.create_all(engine)
