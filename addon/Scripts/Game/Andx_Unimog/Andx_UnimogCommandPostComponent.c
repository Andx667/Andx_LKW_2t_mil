[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Cabin as command post: ladder, supports, masts, door, lamps, generator and spawn point")]
class Andx_UnimogCommandPostComponentClass : Andx_UnimogStationComponentClass
{
}

//! Order: supports down and ladder to the ground, masts up, then the spawn point works and the cabin can be entered. Packing up runs backwards.
class Andx_UnimogCommandPostComponent : Andx_UnimogStationComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.CheckBox, desc: "Door open at the start, only while set up"), RplProp(onRplName: "OnChanged")]
	protected bool m_bDoorOpen;

	[Attribute("0 0 0", UIWidgets.EditBox, "Upper end of the ladder while it is stowed")]
	protected vector m_vLadderStowed;

	[Attribute("0 0 0", UIWidgets.EditBox, "Upper end of the ladder at the edge of the bed")]
	protected vector m_vLadderSet;

	[Attribute("0 0 0", UIWidgets.EditBox, "Hinge of the handrail, seen from the ladder")]
	protected vector m_vRail;

	[Attribute("0 0 0", UIWidgets.EditBox, "Origin of masts and supports")]
	protected vector m_vCabin;

	[Attribute("1.52", UIWidgets.EditBox, "Metres that one section of the masts slides out of the one below")]
	protected float m_fRaise;

	protected static const float LEAN = 34; // degrees, the steps of the ladder are level then
	protected static const float DOOR_ANGLE = 97;
	protected static const float SET_UP_TIME = 9; // seconds
	protected static const float DOOR_TIME = 1.3;
	protected static const int CLOSES_AFTER = 4000; // ms, a door that opened by itself
	protected static const float FEET_DOWN = 0.2; // shares of the time: supports until here
	protected static const float LADDER_DOWN = 0.45;
	protected static const float MASTS_START = 0.35;
	protected static const float RODS_CLEAR = 0.3; // share of the masts' way after which the slanting rods are above the cabin
	protected static const float FEET_WAY = 0.5; // metres
	protected static const int SECTIONS = 4;

	protected float m_fDoor; // 0 closed, 1 open

	//------------------------------------------------------------------------------------------------
	static Andx_UnimogCommandPostComponent Get(IEntity part)
	{
		if (!part)
			return null;

		return Andx_UnimogCommandPostComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogCommandPostComponent));
	}

	//------------------------------------------------------------------------------------------------
	bool IsDoorOpen()
	{
		return m_bDoorOpen;
	}

	//------------------------------------------------------------------------------------------------
	override string GetName()
	{
		return "command post";
	}

	//------------------------------------------------------------------------------------------------
	override protected float GetSetUpTime()
	{
		return SET_UP_TIME;
	}

	//------------------------------------------------------------------------------------------------
	//! The door closes with it
	override void SetUp(bool setUp)
	{
		if (setUp != m_bSetUp)
			Set(setUp, false);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: changes the state for everybody. A door moved by hand stays that way
	void Set(bool setUp, bool doorOpen)
	{
		if (!Replication.IsServer())
			return;

		GetGame().GetCallqueue().Remove(CloseDoor);
		doorOpen = doorOpen && setUp;
		if (setUp == m_bSetUp && doorOpen == m_bDoorOpen)
			return;

		m_bSetUp = setUp;
		m_bDoorOpen = doorOpen;
		Replication.BumpMe();
		OnChanged();
	}

	//------------------------------------------------------------------------------------------------
	//! Server: somebody gets in or out. A closed door opens and closes again on its own, an open one stays as it is
	void PassDoor()
	{
		ScriptCallQueue queue = GetGame().GetCallqueue();
		if (!Replication.IsServer() || !IsReady() || (m_bDoorOpen && queue.GetRemainingTime(CloseDoor) < 0))
			return;

		Set(true, true);
		queue.CallLater(CloseDoor, CLOSES_AFTER);
	}

	//------------------------------------------------------------------------------------------------
	protected void CloseDoor()
	{
		Set(m_bSetUp, false);
	}

	//------------------------------------------------------------------------------------------------
	//! Shows a part at a height above its place
	protected void Raise(string slotName, bool visible, float height)
	{
		if (!IsFilled(slotName))
			return;

		Show(slotName, visible);
		vector place[4];
		Math3D.MatrixIdentity4(place);
		place[3] = m_vCabin + Vector(0, height, 0);
		Slot(slotName).OverrideTransformLS(place);
	}

	//------------------------------------------------------------------------------------------------
	//! The door needs the ladder out of its way, the ladder waits for the door
	override protected bool Advance(float seconds)
	{
		float setUp = m_bSetUp;
		float door = m_bSetUp && m_bDoorOpen;
		if (seconds > 0)
		{
			if (door == 0 || m_fSet >= 1)
				m_fDoor = Approach(m_fDoor, door, seconds / DOOR_TIME);
			if (m_bSetUp || m_fDoor <= 0)
				super.Advance(seconds);
		}
		else
		{
			super.Advance(0);
			m_fDoor = door;
		}

		return m_fSet == setUp && m_fDoor == door;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Place()
	{
		if (!IsFilled("FM1_Ladder") || !IsFilled("FM1_Door") || !IsFilled("FM1_Mast_Cable"))
			return false;

		bool shown = m_fSet > 0;
		Show("FM1_Legs", shown);
		Raise("FM1_Feet", shown, FEET_WAY * (1 - Way(0, FEET_DOWN)));

		// the uppermost section goes the whole way, the lowest a quarter of it
		float raise = Way(MASTS_START, 1);
		Show("FM1_Masts", shown);
		for (int i = 1; i <= SECTIONS; i++)
		{
			Raise("FM1_Mast_" + i, shown, -m_fRaise * i * (1 - raise));
		}

		Raise("FM1_Mast_Rods", raise > RODS_CLEAR, -m_fRaise * SECTIONS * (1 - raise));
		Show("FM1_Mast_Cable", raise >= 1);

		// in a bow: away from the cabin, then down to the edge
		float way = Way(0, LADDER_DOWN);
		vector middle = (m_vLadderStowed + m_vLadderSet) * 0.5 + "0 0.45 -0.7";
		float lean = LEAN * Math.DEG2RAD * way;
		vector ladder[4];
		ladder[0] = "1 0 0";
		ladder[1] = Vector(0, Math.Cos(lean), Math.Sin(lean));
		ladder[2] = Vector(0, -Math.Sin(lean), Math.Cos(lean));
		ladder[3] = m_vLadderStowed * ((1 - way) * (1 - way)) + middle * (2 * way * (1 - way)) + m_vLadderSet * (way * way);
		Slot("FM1_Ladder").OverrideTransformLS(ladder);

		IEntity rail = Slot("FM1_Ladder").GetAttachedEntity().GetChildren();
		if (rail)
		{
			vector turned[4];
			Turn(90 * way, m_vRail, turned);
			rail.SetLocalTransform(turned);
			rail.Update();
		}

		vector door[4];
		Turn(DOOR_ANGLE * m_fDoor * m_fDoor * (3 - 2 * m_fDoor), m_vHinge, door);
		Slot("FM1_Door").OverrideTransformLS(door);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override protected void SetGlow(bool on)
	{
		if (!IsFilled("FM1_Room"))
			return;

		ParametricMaterialInstanceComponent glow = ParametricMaterialInstanceComponent.Cast(Slot("FM1_Room").GetAttachedEntity().FindComponent(ParametricMaterialInstanceComponent));
		if (glow)
			glow.SetEmissiveMultiplier(on);
	}

	//------------------------------------------------------------------------------------------------
	//! Server: keeps the spawn point in step
	override protected void OnCheck()
	{
		if (!Replication.IsServer())
			return;

		SCR_SpawnPoint spawnPoint = FindSpawnPoint();
		if (spawnPoint)
			spawnPoint.SetSpawnPointEnabled_S(IsReady() && !m_bWreck);
	}

	//------------------------------------------------------------------------------------------------
	protected SCR_SpawnPoint FindSpawnPoint()
	{
		EntitySlotInfo body = Slot("Body");
		if (!body || !body.GetAttachedEntity())
			return null;

		for (IEntity child = body.GetAttachedEntity().GetChildren(); child; child = child.GetSibling())
		{
			SCR_SpawnPoint spawnPoint = SCR_SpawnPoint.Cast(child);
			if (spawnPoint)
				return spawnPoint;
		}

		return null;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplSave(ScriptBitWriter writer)
	{
		writer.WriteBool(m_bDoorOpen);
		return super.RplSave(writer);
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		return reader.ReadBool(m_bDoorOpen) && super.RplLoad(reader);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(CloseDoor);

		super.OnDelete(owner);
	}
}

//! Door of the cabin, only while it is set up
class Andx_UnimogCabinDoorAction : Andx_UnimogStationAction
{
	protected Andx_UnimogCommandPostComponent m_Post;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		super.Init(pOwnerEntity, pManagerComponent);
		m_Post = Andx_UnimogCommandPostComponent.Cast(m_Station);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return super.CanBeShownScript(user) && m_Post && m_Post.IsReady();
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (Replication.IsServer() && CanBeShownScript(pUserEntity))
			m_Post.Set(true, !m_Post.IsDoorOpen());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Post && m_Post.IsDoorOpen())
			outName = "Close cabin door";
		else
			outName = "Open cabin door";

		return true;
	}
}

//! Seats in the cabin: only over the ladder, so only while the command post is set up. Getting out always works
class Andx_UnimogCabinGetInAction : SCR_GetInUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBePerformedScript(IEntity user)
	{
		Andx_UnimogCommandPostComponent post = Andx_UnimogCommandPostComponent.Get(GetOwner());
		if (!post || post.IsReady())
			return super.CanBePerformedScript(user);

		SetCannotPerformReason("Command post not set up");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_UnimogCommandPostComponent post = Andx_UnimogCommandPostComponent.Get(pOwnerEntity);
		if (post)
			post.PassDoor();

		super.PerformAction(pOwnerEntity, pUserEntity);
	}
}
