//! How far the ambulance heals people standing around its rear
enum Andx_EUnimogHealing
{
	Full,
	Stabilise,
	Off
}

[ComponentEditorProps(category: "Andx/Unimog", description: "Ambulance: how far it heals, and doors that open by themselves for whoever gets in, is loaded or leaves")]
class Andx_UnimogAmbulanceComponentClass : ScriptComponentClass
{
}

//! Sits on the truck. The healing and loading stations on the medical box ask it.
class Andx_UnimogAmbulanceComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "Healing at the rear. Full: like the game's ambulances. Stabilise: health only up to half. Off: only what the crew treats by hand", enumType: Andx_EUnimogHealing), RplProp()]
	protected Andx_EUnimogHealing m_eHealing;

	[Attribute("", UIWidgets.Auto, "Signals of the rear doors and their ladder")]
	protected ref array<string> m_aRearDoors;

	[Attribute("", UIWidgets.Auto, "Signals of the side door and its step")]
	protected ref array<string> m_aSideDoor;

	[Attribute("3", UIWidgets.EditBox, "Number of the side door in the list of doors")]
	protected int m_iSideDoor;

	[Attribute("4", UIWidgets.EditBox, "Seconds after which a door that opened by itself closes again")]
	protected float m_fClosesAfter;

	protected static const int SECTION_BOX = 1; // compartment section of the seats in the box, the cab has 0

	protected SignalsManagerComponent m_Signals;
	protected IEntity m_LastLeft;
	protected float m_fLastLeft = -1000; // ms
	protected float m_fAsked = -1000; // ms

	//------------------------------------------------------------------------------------------------
	static Andx_UnimogAmbulanceComponent Get(IEntity part)
	{
		if (!part)
			return null;

		return Andx_UnimogAmbulanceComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogAmbulanceComponent));
	}

	//------------------------------------------------------------------------------------------------
	Andx_EUnimogHealing GetHealing()
	{
		return m_eHealing;
	}

	//------------------------------------------------------------------------------------------------
	//! Server only
	void SetHealing(Andx_EUnimogHealing healing)
	{
		if (healing == m_eHealing || !Replication.IsServer())
			return;

		m_eHealing = healing;
		Replication.BumpMe();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: somebody passes a door. A closed one opens and closes again on its own, an open one stays as it is
	void PassDoor(int door)
	{
		if (!Replication.IsServer() || !m_Signals || Andx_UnimogPartComponent.IsWreck(GetOwner()))
			return;

		m_fAsked = GetGame().GetWorld().GetWorldTime();
		ScriptCallQueue queue = GetGame().GetCallqueue();
		int time = m_fClosesAfter * 1000;
		if (door == m_iSideDoor)
		{
			if (IsOpen(m_aSideDoor) && queue.GetRemainingTime(CloseSide) < 0)
				return; // opened by hand

			Move(m_aSideDoor, true);
			queue.Remove(CloseSide);
			queue.CallLater(CloseSide, time);
			return;
		}

		if (IsOpen(m_aRearDoors) && queue.GetRemainingTime(CloseRear) < 0)
			return;

		Move(m_aRearDoors, true);
		queue.Remove(CloseRear);
		queue.CallLater(CloseRear, time);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsOpen(notnull array<string> signals)
	{
		return !signals.IsEmpty() && m_Signals.GetSignalValue(m_Signals.AddOrFindSignal(signals[0])) > 0.5;
	}

	//------------------------------------------------------------------------------------------------
	bool IsRearOpen()
	{
		if (!m_Signals)
			m_Signals = SignalsManagerComponent.Cast(GetOwner().FindComponent(SignalsManagerComponent));

		return m_Signals && IsOpen(m_aRearDoors);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: a door moved by hand stays that way
	void KeepDoor(string signalName)
	{
		if (m_aSideDoor.Contains(signalName))
			GetGame().GetCallqueue().Remove(CloseSide);
		else if (m_aRearDoors.Contains(signalName))
			GetGame().GetCallqueue().Remove(CloseRear);
	}

	//------------------------------------------------------------------------------------------------
	protected void Move(notnull array<string> signals, bool open)
	{
		foreach (string signalName : signals)
			Andx_UnimogSignalsComponent.Set(GetOwner(), signalName, open);
	}

	//------------------------------------------------------------------------------------------------
	protected void CloseRear()
	{
		Move(m_aRearDoors, false);
	}

	//------------------------------------------------------------------------------------------------
	protected void CloseSide()
	{
		Move(m_aSideDoor, false);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsBoxSeat(notnull BaseCompartmentManagerComponent manager, int managerId, int slotId)
	{
		BaseCompartmentSlot seat = manager.FindCompartment(slotId, managerId);
		return seat && seat.GetCompartmentSection() == SECTION_BOX;
	}

	//------------------------------------------------------------------------------------------------
	//! Loading, taking out, AI and other mods: whoever comes or goes without having named a door uses the rear. Changing seats needs none
	protected void OnCompartmentEntered(IEntity vehicle, BaseCompartmentManagerComponent manager, IEntity occupant, int managerId, int slotId)
	{
		float now = GetGame().GetWorld().GetWorldTime();
		bool changed = occupant == m_LastLeft && now - m_fLastLeft < 1000;
		if (!changed && now - m_fAsked > 3000 && IsBoxSeat(manager, managerId, slotId))
			PassDoor(-1);
	}

	//------------------------------------------------------------------------------------------------
	protected void OnCompartmentLeft(IEntity vehicle, BaseCompartmentManagerComponent manager, IEntity occupant, int managerId, int slotId)
	{
		m_LastLeft = occupant;
		m_fLastLeft = GetGame().GetWorld().GetWorldTime();
		if (IsBoxSeat(manager, managerId, slotId))
			GetGame().GetCallqueue().CallLater(CheckLeft, 300, false, occupant);
	}

	//------------------------------------------------------------------------------------------------
	protected void CheckLeft(IEntity person)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(person);
		if (character && !character.IsInVehicle() && GetGame().GetWorld().GetWorldTime() - m_fAsked > 3000)
			PassDoor(-1);
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		if (!GetGame().InPlayMode() || !Replication.IsServer())
			return;

		m_Signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		EventHandlerManagerComponent events = EventHandlerManagerComponent.Cast(owner.FindComponent(EventHandlerManagerComponent));
		if (!events)
			return;

		events.RegisterScriptHandler("OnCompartmentEntered", this, OnCompartmentEntered, false);
		events.RegisterScriptHandler("OnCompartmentLeft", this, OnCompartmentLeft, false);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
		{
			GetGame().GetCallqueue().Remove(CloseRear);
			GetGame().GetCallqueue().Remove(CloseSide);
			GetGame().GetCallqueue().Remove(CheckLeft);
		}

		super.OnDelete(owner);
	}
}

[ComponentEditorProps(category: "Andx/Unimog", description: "The game's healing station, limited by the setting of the ambulance")]
class Andx_UnimogHealStationComponentClass : SCR_HealSupportStationComponentClass
{
}

//! Everything but the limit is the game's own
class Andx_UnimogHealStationComponent : SCR_HealSupportStationComponent
{
	[Attribute("0.5", UIWidgets.Slider, "Health up to which it heals when it only stabilises. A medical kit alone reaches 0.25 anywhere, less than that has no effect", "0.05 1 0.05")]
	protected float m_fStabiliseHealth;

	[Attribute("1", UIWidgets.Slider, "The same for blood. A medical kit alone reaches 1", "0.05 1 0.05")]
	protected float m_fStabiliseBlood;

	//------------------------------------------------------------------------------------------------
	protected Andx_EUnimogHealing GetHealing()
	{
		Andx_UnimogAmbulanceComponent ambulance = Andx_UnimogAmbulanceComponent.Get(GetOwner());
		if (!ambulance)
			return Andx_EUnimogHealing.Full;

		return ambulance.GetHealing();
	}

	//------------------------------------------------------------------------------------------------
	override bool IsEnabled()
	{
		return super.IsEnabled() && GetHealing() != Andx_EUnimogHealing.Off;
	}

	//------------------------------------------------------------------------------------------------
	protected void UseSetting()
	{
		if (GetHealing() == Andx_EUnimogHealing.Stabilise)
		{
			m_fMaxHealScaled = m_fStabiliseHealth;
			m_fMaxBloodScaled = m_fStabiliseBlood;
		}
		else
		{
			m_fMaxHealScaled = 1;
			m_fMaxBloodScaled = 1;
		}
	}

	//------------------------------------------------------------------------------------------------
	override bool IsValid(IEntity actionOwner, IEntity actionUser, SCR_BaseUseSupportStationAction action, vector actionPosition, out ESupportStationReasonInvalid reasonInvalid, out int supplyAmount)
	{
		UseSetting();
		return super.IsValid(actionOwner, actionUser, action, actionPosition, reasonInvalid, supplyAmount);
	}

	//------------------------------------------------------------------------------------------------
	override void OnExecutedServer(notnull IEntity actionOwner, notnull IEntity actionUser, notnull SCR_BaseUseSupportStationAction action)
	{
		UseSetting();
		super.OnExecutedServer(actionOwner, actionUser, action);
	}
}

//! Seats and stretchers in the box: opens the door that is used. The key for getting in runs this action as well
class Andx_UnimogGetInAction : SCR_GetInUserAction
{
	//------------------------------------------------------------------------------------------------
	//! Not for places that are folded away
	override bool CanBeShownScript(IEntity user)
	{
		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(GetOwner());
		return (!seating || seating.IsThere(GetCompartmentSlot())) && super.CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_UnimogAmbulanceComponent ambulance = Andx_UnimogAmbulanceComponent.Get(pOwnerEntity);
		if (ambulance)
			ambulance.PassDoor(GetRelevantDoorIndex(pUserEntity));

		super.PerformAction(pOwnerEntity, pUserEntity);
	}
}
