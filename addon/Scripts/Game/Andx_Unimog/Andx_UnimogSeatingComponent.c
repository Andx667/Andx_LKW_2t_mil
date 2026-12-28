[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Ambulance: each patient side of the box carries two stretchers or a bench for three")]
class Andx_UnimogSeatingComponentClass : ScriptComponentClass
{
}

//! Upper carrier folded up and bench set up, or carrier down with both stretchers. The server decides, places that are not there
//! are neither offered to players nor given to casualties or AI.
class Andx_UnimogSeatingComponent : ScriptComponent
{
	[Attribute("0", UIWidgets.ComboBox, "Sides with a bench instead of the stretchers", enums: ParamEnumArray.FromEnum(Andx_EUnimogSeating)), RplProp(onRplName: "Show")]
	protected Andx_EUnimogSeating m_eSeated;

	[Attribute("2", UIWidgets.EditBox, "Sides of the box that carry patients: 2, or 1 for only the left one", "1 2 1")]
	protected int m_iSides;

	protected static const ref array<string> CARRIERS = {"Unimog_KrKw_Carrier_L", "Unimog_KrKw_Carrier_R"}; // signals
	protected static const ref array<string> LYING = {"KrKw_Lying_L", "KrKw_Lying_R"}; // slots
	protected static const ref array<string> SEATS = {"KrKw_Seats_L", "KrKw_Seats_R"};
	protected static const int PLACES = 3; // on a bench
	protected static const int INTERVAL = 1000;

	protected ref array<BaseCompartmentSlot> m_aStretchers = {};
	protected ref array<BaseCompartmentSlot> m_aBenches = {};

	//------------------------------------------------------------------------------------------------
	static Andx_UnimogSeatingComponent Get(IEntity part)
	{
		if (!part)
			return null;

		return Andx_UnimogSeatingComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogSeatingComponent));
	}

	//------------------------------------------------------------------------------------------------
	Andx_EUnimogSeating GetSeated()
	{
		return m_eSeated;
	}

	//------------------------------------------------------------------------------------------------
	int GetSides()
	{
		return m_iSides;
	}

	//------------------------------------------------------------------------------------------------
	//! \param[in] side 0 left, 1 right
	bool IsSeated(int side)
	{
		return m_eSeated & (1 << side);
	}

	//------------------------------------------------------------------------------------------------
	//! The seats stand in the prefab in this order: stretchers by turns left and right, then the left bench, then the right one
	protected void FindPlaces()
	{
		if (!m_aStretchers.IsEmpty())
			return;

		BaseCompartmentManagerComponent manager = BaseCompartmentManagerComponent.Cast(GetOwner().FindComponent(BaseCompartmentManagerComponent));
		if (!manager)
			return;

		array<BaseCompartmentSlot> places = {};
		manager.GetCompartments(places);
		foreach (BaseCompartmentSlot place : places)
		{
			if (SCR_PatientCompartmentSlot.Cast(place))
				m_aStretchers.Insert(place);
			else if (CargoCompartmentSlot.Cast(place) && !SCR_DoctorCompartmentSlot.Cast(place) && place.GetCompartmentSection() == 1)
				m_aBenches.Insert(place);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! \return false for a place that is folded away at the moment. Always true for the medic seat and the cab
	bool IsThere(BaseCompartmentSlot place)
	{
		FindPlaces();
		int i = m_aStretchers.Find(place);
		if (i >= 0)
			return !IsSeated(i % m_iSides);

		i = m_aBenches.Find(place);
		return i < 0 || IsSeated(i / PLACES);
	}

	//------------------------------------------------------------------------------------------------
	BaseCompartmentSlot GetFreeStretcher()
	{
		FindPlaces();
		foreach (BaseCompartmentSlot place : m_aStretchers)
		{
			if (IsThere(place) && !place.GetOccupant() && !place.IsReserved())
				return place;
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	//! Nobody lies or sits on this side
	bool IsEmpty(int side)
	{
		FindPlaces();
		foreach (int i, BaseCompartmentSlot place : m_aStretchers)
		{
			if (i % m_iSides == side && (place.GetOccupant() || place.IsReserved()))
				return false;
		}

		foreach (int j, BaseCompartmentSlot seat : m_aBenches)
		{
			if (j / PLACES == side && (seat.GetOccupant() || seat.IsReserved()))
				return false;
		}

		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Server only. Sides with somebody on them stay as they are
	void SetSeated(Andx_EUnimogSeating seated)
	{
		if (!Replication.IsServer() || Andx_UnimogPartComponent.IsWreck(GetOwner()))
			return;

		int result = m_eSeated;
		for (int side = 0; side < m_iSides; side++)
		{
			int bit = 1 << side;
			if ((seated & bit) != (m_eSeated & bit) && IsEmpty(side))
				result = result ^ bit;
		}

		if (result == m_eSeated)
			return;

		m_eSeated = result;
		Replication.BumpMe();
		Move();
		Show();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: the carriers follow their signals
	protected void Move()
	{
		for (int side = 0; side < m_iSides; side++)
			Andx_UnimogSignalsComponent.Set(GetOwner(), CARRIERS[side], IsSeated(side));
	}

	//------------------------------------------------------------------------------------------------
	protected void ShowPart(notnull SlotManagerComponent slots, string slotName, bool visible)
	{
		EntitySlotInfo slot = slots.GetSlotByName(slotName);
		if (!slot || !slot.GetAttachedEntity())
			return;

		if (visible)
			slot.GetAttachedEntity().SetFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
		else
			slot.GetAttachedEntity().ClearFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
	}

	//------------------------------------------------------------------------------------------------
	//! On every computer. Repeated now and then: parts arrive late, and AI groups give seats free again on their own
	protected void Show()
	{
		IEntity owner = GetOwner();
		if (!owner || Andx_UnimogPartComponent.IsWreck(owner))
			return;

		SlotManagerComponent slots = SlotManagerComponent.Cast(owner.FindComponent(SlotManagerComponent));
		if (!slots)
			return;

		for (int side = 0; side < m_iSides; side++)
		{
			ShowPart(slots, LYING[side], !IsSeated(side));
			ShowPart(slots, SEATS[side], IsSeated(side));
		}

		FindPlaces();
		foreach (BaseCompartmentSlot place : m_aStretchers)
			Offer(place);

		foreach (BaseCompartmentSlot seat : m_aBenches)
			Offer(seat);
	}

	//------------------------------------------------------------------------------------------------
	//! Keeps AI away from places that are not there, and gives back only those we took
	protected void Offer(notnull BaseCompartmentSlot place)
	{
		if (!IsThere(place))
		{
			place.SetCompartmentAccessible(false);
			m_sTaken.Insert(place);
		}
		else if (m_sTaken.Contains(place))
		{
			place.SetCompartmentAccessible(true);
			m_sTaken.RemoveItem(place);
		}
	}

	protected ref set<BaseCompartmentSlot> m_sTaken = new set<BaseCompartmentSlot>();

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		if (!GetGame().InPlayMode())
			return;

		if (Replication.IsServer() && m_eSeated)
			Move();

		Show();
		GetGame().GetCallqueue().CallLater(Show, INTERVAL, true);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Show);

		super.OnDelete(owner);
	}
}

//! Bits: 1 left, 2 right
enum Andx_EUnimogSeating
{
	Lying,
	Left,
	Right,
	Both
}

//! At the open rear: turns one side from stretchers to bench and back
class Andx_UnimogSeatingAction : ScriptedUserAction
{
	[Attribute("0", UIWidgets.ComboBox, "Side", enums: { ParamEnum("Left", "0"), ParamEnum("Right", "1") })]
	protected int m_iSide;

	//------------------------------------------------------------------------------------------------
	//! From outside through the open rear, from inside always
	override bool CanBeShownScript(IEntity user)
	{
		Andx_UnimogAmbulanceComponent ambulance = Andx_UnimogAmbulanceComponent.Get(GetOwner());
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!ambulance || !character || !Andx_UnimogSeatingComponent.Get(GetOwner()) || Andx_UnimogPartComponent.IsWreck(GetOwner()))
			return false;

		return character.IsInVehicle() || ambulance.IsRearOpen();
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (Andx_UnimogSeatingComponent.Get(GetOwner()).IsEmpty(m_iSide))
			return true;

		SetCannotPerformReason("Side is occupied");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(pOwnerEntity);
		if (seating && Replication.IsServer())
			seating.SetSeated(seating.GetSeated() ^ (1 << m_iSide));
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(GetOwner());
		outName = "Set up bench";
		if (seating && seating.IsSeated(m_iSide))
			outName = "Set up stretchers";

		return true;
	}
}

//! Places in the box that may be folded away
class Andx_UnimogSwitchSeatAction : SCR_SwitchSeatAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(GetOwner());
		return (!seating || seating.IsThere(GetCompartmentSlot())) && super.CanBeShownScript(user);
	}
}

[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "The game's station for loading casualties, uses only stretchers that are set up")]
class Andx_UnimogLoadStationComponentClass : SCR_LoadCasualtySupportStationComponentClass
{
}

class Andx_UnimogLoadStationComponent : SCR_LoadCasualtySupportStationComponent
{
	//------------------------------------------------------------------------------------------------
	override bool IsValid(IEntity actionOwner, IEntity actionUser, SCR_BaseUseSupportStationAction action, vector actionPosition, out ESupportStationReasonInvalid reasonInvalid, out int supplyAmount)
	{
		if (!super.IsValid(actionOwner, actionUser, action, actionPosition, reasonInvalid, supplyAmount))
			return false;

		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(GetOwner());
		if (!seating || seating.GetFreeStretcher())
			return true;

		reasonInvalid = ESupportStationReasonInvalid.LOAD_CASUALTY_NO_SPACE;
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! The game would take the first free stretcher even if it is folded away
	override void OnExecutedServer(notnull IEntity actionOwner, notnull IEntity actionUser, notnull SCR_BaseUseSupportStationAction action)
	{
		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(GetOwner());
		if (!seating || seating.GetSeated() == Andx_EUnimogSeating.Lying)
		{
			super.OnExecutedServer(actionOwner, actionUser, action);
			return;
		}

		ChimeraCharacter casualty = ChimeraCharacter.Cast(actionOwner);
		BaseCompartmentSlot stretcher = seating.GetFreeStretcher();
		if (!casualty || !stretcher)
			return;

		SCR_CompartmentAccessComponent access = SCR_CompartmentAccessComponent.Cast(casualty.GetCompartmentAccessComponent());
		ChimeraWorld world = GetGame().GetWorld();
		if (!access || !access.MoveInVehicle(m_CompartmentManagerOwner, ECompartmentType.CARGO, world.IsGameTimePaused(), stretcher))
			return;

		RplId ownerId, userId;
		int playerId;
		FindEntityIds(actionOwner, actionUser, ownerId, userId, playerId);
		OnExecute(actionOwner, actionUser, playerId, action);
	}
}
