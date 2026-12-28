[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Base of everything that is set up at a standstill and packed up before driving")]
class Andx_UnimogStationComponentClass : ScriptComponentClass
{
}

//! Command post and workshop. What moves is an entity of its own without replication, in the slots of the truck: the server decides on the state here, every machine moves the parts itself.
//! The generator runs while the station is set up, and the truck packs up on its own when it drives off.
class Andx_UnimogStationComponent : ScriptComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Set up at the start"), RplProp(onRplName: "OnChanged")]
	protected bool m_bSetUp;

	[Attribute("0 0 0", UIWidgets.EditBox, "Hinge of the door")]
	protected vector m_vHinge;

	[Attribute("0 0 0", UIWidgets.Coords, "Place of the front lamp inside")]
	protected vector m_vLampFront;

	[Attribute("0 0 0", UIWidgets.Coords, "Place of the rear lamp inside. Zero: only one lamp")]
	protected vector m_vLampRear;

	[Attribute("0 0 0", UIWidgets.Coords, "Place of the generator")]
	protected vector m_vGenerator;

	protected static const float MAX_SPEED = 1; // metres per second, faster: packs up
	protected static const int CHECK = 500; // ms
	protected static const float LAMP_RADIUS = 4; // metres
	protected static const float LAMP_BRIGHTNESS = 4; // LV
	protected static const ResourceName GENERATOR = "{C1B84D02A85450C8}Sounds/Props/Military/Generators/Props_PortableGenerator_US.acp";

	protected float m_fSet; // 0 packed up, 1 set up
	protected bool m_bPlaced;
	protected bool m_bMoves;
	protected bool m_bWreck;
	protected bool m_bRuns;
	protected AudioHandle m_Generator;
	protected ref array<LightEntity> m_aLights = {};

	//------------------------------------------------------------------------------------------------
	static Andx_UnimogStationComponent GetStation(IEntity part)
	{
		if (!part)
			return null;

		return Andx_UnimogStationComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogStationComponent));
	}

	//------------------------------------------------------------------------------------------------
	//! \return what it is called in actions
	string GetName()
	{
		return string.Empty;
	}

	//------------------------------------------------------------------------------------------------
	bool IsSetUp()
	{
		return m_bSetUp;
	}

	//------------------------------------------------------------------------------------------------
	//! \return true once everything stands
	bool IsReady()
	{
		return m_bSetUp && m_fSet >= 1;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: sets up or packs up for everybody
	void SetUp(bool setUp)
	{
		if (setUp == m_bSetUp || !Replication.IsServer())
			return;

		m_bSetUp = setUp;
		Replication.BumpMe();
		OnChanged();
	}

	//------------------------------------------------------------------------------------------------
	//! \return seconds from packed up to set up
	protected float GetSetUpTime()
	{
		return 1;
	}

	//------------------------------------------------------------------------------------------------
	//! Puts all parts where the values say
	//! \return false while the slots are still empty
	protected bool Place()
	{
		return true;
	}

	//------------------------------------------------------------------------------------------------
	//! Moves the values on. Zero seconds: at once to the end
	//! \return true at the end
	protected bool Advance(float seconds)
	{
		float target = m_bSetUp;
		if (seconds > 0)
			m_fSet = Approach(m_fSet, target, seconds / GetSetUpTime());
		else
			m_fSet = target;

		return m_fSet == target;
	}

	//------------------------------------------------------------------------------------------------
	//! Every half second on every machine
	protected void OnCheck()
	{
	}

	//------------------------------------------------------------------------------------------------
	//! Displays and the like, together with the lamps
	protected void SetGlow(bool on)
	{
	}

	//------------------------------------------------------------------------------------------------
	protected void OnChanged()
	{
		if (m_bMoves || !GetGame().InPlayMode())
			return;

		m_bMoves = true;
		GetGame().GetCallqueue().CallLater(Tick, 0, true, GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	protected EntitySlotInfo Slot(string slotName)
	{
		SlotManagerComponent slots = SlotManagerComponent.Cast(GetOwner().FindComponent(SlotManagerComponent));
		if (!slots)
			return null;

		return slots.GetSlotByName(slotName);
	}

	//------------------------------------------------------------------------------------------------
	//! \param from, to share of the whole time in which this part moves
	//! \return its way from 0 to 1, soft at both ends
	protected float Way(float from, float to)
	{
		float value = Math.Clamp((m_fSet - from) / (to - from), 0, 1);
		return value * value * (3 - 2 * value);
	}

	//------------------------------------------------------------------------------------------------
	//! Turned about the upright axis, so that what points to the left swings to the rear
	protected void Turn(float degrees, vector place, out vector transform[4])
	{
		float angle = degrees * Math.DEG2RAD;
		transform[0] = Vector(Math.Cos(angle), 0, Math.Sin(angle));
		transform[1] = "0 1 0";
		transform[2] = Vector(-Math.Sin(angle), 0, Math.Cos(angle));
		transform[3] = place;
	}

	//------------------------------------------------------------------------------------------------
	protected float Approach(float value, float target, float pace)
	{
		if (value < target)
			return Math.Min(value + pace, target);

		return Math.Max(value - pace, target);
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsFilled(string slotName)
	{
		EntitySlotInfo slot = Slot(slotName);
		return slot && slot.GetAttachedEntity();
	}

	//------------------------------------------------------------------------------------------------
	protected void Show(string slotName, bool visible)
	{
		if (!IsFilled(slotName))
			return;

		IEntity part = Slot(slotName).GetAttachedEntity();
		if (visible && !m_bWreck)
			part.SetFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
		else
			part.ClearFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true);
	}

	//------------------------------------------------------------------------------------------------
	//! By timer, not EOnFrame: the engine does not call that on clients for vehicles they do not simulate
	protected void Tick(IEntity owner)
	{
		if (!owner)
			return;

		float seconds; // the first time at once, without movement
		if (m_bPlaced)
			seconds = owner.GetWorld().GetTimeSlice();

		bool done = Advance(seconds);
		if (!Place())
			return;

		m_bPlaced = true;
		Show("Generator_Cover", m_fSet <= 0);
		Show("Generator_Hose", m_fSet > 0);
		SetPower(m_fSet > 0 && !m_bWreck);
		if (!done)
			return;

		m_bMoves = false;
		GetGame().GetCallqueue().Remove(Tick);
	}

	//------------------------------------------------------------------------------------------------
	//! The generator runs and the lamps shine only while the station is set up. A server without a picture needs none of it. The walls keep the light inside by their shadow
	protected void SetPower(bool on)
	{
		if (on == m_bRuns || System.IsConsoleApp())
			return;

		m_bRuns = on;
		SetGlow(on);
		if (!on)
		{
			AudioSystem.TerminateSound(m_Generator);
			foreach (LightEntity light : m_aLights)
			{
				if (light)
					delete light;
			}

			m_aLights.Clear();
			return;
		}

		vector place[4];
		GetOwner().GetWorldTransform(place);
		place[3] = GetOwner().CoordToParent(m_vGenerator);
		m_Generator = AudioSystem.PlayEvent(GENERATOR, "SOUND_GENERATOR_LP", place);

		array<vector> places = {m_vLampFront}; // a list of points in the prefab is read wrongly
		if (m_vLampRear != vector.Zero)
			places.Insert(m_vLampRear);

		foreach (vector lamp : places)
		{
			LightEntity light = LightEntity.CreateLight(LightType.POINT, LightFlags.CASTSHADOW, LAMP_RADIUS, Color.FromRGBA(255, 247, 228, 255), LAMP_BRIGHTNESS, GetOwner().CoordToParent(lamp));
			if (!light)
				continue;

			GetOwner().AddChild(light, -1, EAddChildFlags.AUTO_TRANSFORM);
			light.SetOrigin(GetOwner().CoordToParent(lamp)); // attaching has moved it
			light.SetLensFlareType(LightLensFlareType.Disabled);
			m_aLights.Insert(light);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Everywhere: dark once destroyed. Server: packs up when the truck drives off
	protected void Check(IEntity owner)
	{
		if (!owner)
			return;

		bool wreck = Andx_UnimogPartComponent.IsWreck(owner);
		if (wreck != m_bWreck) // Andx_UnimogPartComponent hides the parts and brings them all back after a repair, a moment later
		{
			m_bWreck = wreck;
			if (wreck)
				SetPower(false);

			GetGame().GetCallqueue().CallLater(OnChanged, CHECK);
		}

		if (m_bSetUp && Replication.IsServer())
		{
			Physics physics = owner.GetPhysics();
			if (wreck || (physics && physics.GetVelocity().Length() > MAX_SPEED))
				SetUp(false);
		}

		OnCheck();
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later: they see the parts at their place at once
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bSetUp);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		if (!reader.ReadBool(m_bSetUp))
			return false;

		m_bPlaced = false;
		OnChanged();
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode())
			return;

		OnChanged();
		GetGame().GetCallqueue().CallLater(Check, CHECK, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
		{
			GetGame().GetCallqueue().Remove(Check);
			GetGame().GetCallqueue().Remove(Tick);
			GetGame().GetCallqueue().Remove(OnChanged);
		}

		if (m_bRuns)
			AudioSystem.TerminateSound(m_Generator);

		m_aLights.Clear(); // children, deleted with the truck
		super.OnDelete(owner);
	}
}

//! At the rear: sets the station up or packs it up
class Andx_UnimogStationAction : ScriptedUserAction
{
	protected Andx_UnimogStationComponent m_Station;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Station = Andx_UnimogStationComponent.Cast(pOwnerEntity.FindComponent(Andx_UnimogStationComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Station && ChimeraCharacter.Cast(user) && !Andx_UnimogPartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		if (Andx_UnimogMarkingsComponent.IsStanding(GetOwner()))
			return true;

		SetCannotPerformReason("The vehicle must stand still");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity) && CanBePerformedScript(pUserEntity))
			m_Station.SetUp(!m_Station.IsSetUp());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (!m_Station)
			return false;

		if (m_Station.IsSetUp())
			outName = "Pack up " + m_Station.GetName();
		else
			outName = "Set up " + m_Station.GetName();

		return true;
	}
}
