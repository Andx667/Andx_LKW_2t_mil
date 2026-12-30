enum Andx_EUnimogRoomLight
{
	Off,
	White,
	Blackout
}

//! One rotating light: a mirror that turns inside a coloured dome. Lit dome, lit mirror and light are only there while it is on
[BaseContainerProps()]
class Andx_UnimogBeacon
{
	[Attribute("0 0 0", UIWidgets.Coords, "Foot of the dome on the vehicle")]
	vector m_vPlace;

	[Attribute("0", UIWidgets.EditBox, "Where it starts, degrees. Real ones never turn in step")]
	float m_fPhase;

	[Attribute("110", UIWidgets.EditBox, "Turns per minute")]
	float m_fPace;

	IEntity m_Reflector;
	IEntity m_Dome;
	IEntity m_Beam;
	LightEntity m_Light;
}

[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Rotating lights on the roof, siren and the lamps in the medical box")]
class Andx_UnimogLampsComponentClass : ScriptComponentClass
{
}

//! The server holds the switches. Everything that shines exists only while it is on, and only on computers with a picture.
class Andx_UnimogLampsComponent : ScriptComponent
{
	[Attribute("0", UIWidgets.CheckBox, "Beacons on", category: "Beacons"), RplProp(onRplName: "Show")]
	protected bool m_bBeacons;

	[Attribute("blue lights", UIWidgets.EditBox, "What the action calls them", category: "Beacons")]
	protected string m_sName;

	[Attribute("25 70 255", UIWidgets.EditBox, "Colour of their light, red green blue up to 255", category: "Beacons")]
	protected vector m_vColour;

	[Attribute("", UIWidgets.Object, category: "Beacons")]
	protected ref array<ref Andx_UnimogBeacon> m_aBeacons;

	[Attribute("", UIWidgets.ResourceNamePicker, "Dome", "et", category: "Beacons")]
	protected ResourceName m_sDome;

	[Attribute("", UIWidgets.ResourceNamePicker, "Bright side", "et", category: "Beacons")]
	protected ResourceName m_sBeam;

	[Attribute("", UIWidgets.ResourceNamePicker, "Mirror and bulb, always there", "et", category: "Beacons")]
	protected ResourceName m_sReflector;

	[Attribute("0", UIWidgets.CheckBox, "Siren on", category: "Siren"), RplProp(onRplName: "Show")]
	protected bool m_bSiren;

	[Attribute("", UIWidgets.EditBox, "Sound event of the siren in the vehicle's sound component, empty: the vehicle has none", category: "Siren")]
	protected string m_sSirenSound;

	[Attribute("0", UIWidgets.ComboBox, "Lamps in the box", enumType: Andx_EUnimogRoomLight, category: "Room"), RplProp(onRplName: "Show")]
	protected Andx_EUnimogRoomLight m_eRoom;

	[Attribute("", UIWidgets.ResourceNamePicker, "Lit lamps, white", "et", category: "Room")]
	protected ResourceName m_sRoomWhite;

	[Attribute("", UIWidgets.ResourceNamePicker, "Lit lamps, blackout", "et", category: "Room")]
	protected ResourceName m_sRoomBlackout;

	[Attribute("0 0 0", UIWidgets.Coords, "Front lamp", category: "Room")]
	protected vector m_vLampFront;

	[Attribute("0 0 0", UIWidgets.Coords, "Rear lamp", category: "Room")]
	protected vector m_vLampRear;

	protected static const float BEAM_RADIUS = 28; // m
	protected static const float BEAM_BRIGHTNESS = 9;
	protected static const float ROOM_RADIUS = 4;
	protected static const float FILL_RADIUS = 1.9;
	protected static const float WHITE_BRIGHTNESS = 3.5;
	protected static const float FILL = 0.4; // share of a second, wide light without shadows, for what walls and ceiling throw back
	protected static const float BLACKOUT_BRIGHTNESS = 2.4;
	protected static const int INTERVAL = 500;

	protected bool m_bTurning;
	protected bool m_bNoReflectors = true;
	protected bool m_bSounding;
	protected AudioHandle m_Siren;
	protected Andx_EUnimogRoomLight m_eShown;
	protected IEntity m_Room;
	protected ref array<LightEntity> m_aRoomLights = {};

	//------------------------------------------------------------------------------------------------
	static Andx_UnimogLampsComponent Get(IEntity part)
	{
		if (!part)
			return null;

		return Andx_UnimogLampsComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogLampsComponent));
	}

	//------------------------------------------------------------------------------------------------
	string GetBeaconName()
	{
		return m_sName;
	}

	//------------------------------------------------------------------------------------------------
	bool AreBeaconsOn()
	{
		return m_bBeacons;
	}

	//------------------------------------------------------------------------------------------------
	//! Server only
	void SetBeacons(bool on)
	{
		if (on == m_bBeacons || !Replication.IsServer())
			return;

		m_bBeacons = on;
		Replication.BumpMe();
		Show();
	}

	//------------------------------------------------------------------------------------------------
	bool HasSiren()
	{
		return !m_sSirenSound.IsEmpty();
	}

	//------------------------------------------------------------------------------------------------
	bool IsSirenOn()
	{
		return m_bSiren;
	}

	//------------------------------------------------------------------------------------------------
	//! Whether this computer plays it right now
	bool IsSirenSounding()
	{
		return m_bSounding && !AudioSystem.IsSoundPlayed(m_Siren);
	}

	//------------------------------------------------------------------------------------------------
	//! Server only. Does not ask for the blue lights, each has its own switch
	void SetSiren(bool on)
	{
		if (on == m_bSiren || !HasSiren() || !Replication.IsServer())
			return;

		m_bSiren = on;
		Replication.BumpMe();
		Show();
	}

	//------------------------------------------------------------------------------------------------
	Andx_EUnimogRoomLight GetRoom()
	{
		return m_eRoom;
	}

	//------------------------------------------------------------------------------------------------
	//! Server only
	void SetRoom(Andx_EUnimogRoomLight light)
	{
		if (light == m_eRoom || !Replication.IsServer())
			return;

		m_eRoom = light;
		Replication.BumpMe();
		Show();
	}

	//------------------------------------------------------------------------------------------------
	protected void Show()
	{
		if (System.IsConsoleApp())
			return;

		bool wreck = Andx_UnimogPartComponent.IsWreck(GetOwner());
		bool turning = m_bBeacons && !wreck;
		if (wreck != m_bNoReflectors)
			ShowReflectors(!wreck);

		if (turning && !m_bTurning)
			StartBeacons();
		else if (!turning && m_bTurning)
			StopBeacons();

		Sound(m_bSiren && HasSiren() && !wreck);

		Andx_EUnimogRoomLight room = m_eRoom;
		if (wreck)
			room = Andx_EUnimogRoomLight.Off;
		if (room != m_eShown)
			ShowRoom(room);
	}

	//------------------------------------------------------------------------------------------------
	//! Every computer plays it by itself. Asked regularly, so it also starts again if the game has dropped it, for example far away
	protected void Sound(bool on)
	{
		if (!on)
		{
			if (m_bSounding)
				AudioSystem.TerminateSound(m_Siren);

			m_bSounding = false;
			return;
		}

		if (m_bSounding && !AudioSystem.IsSoundPlayed(m_Siren)) // "played" means: is over
			return;

		SoundComponent sounds = SoundComponent.Cast(GetOwner().FindComponent(SoundComponent));
		if (!sounds)
			return;

		m_Siren = sounds.SoundEvent(m_sSirenSound);
		m_bSounding = true;
	}

	//------------------------------------------------------------------------------------------------
	protected IEntity Attach(ResourceName prefab, vector place)
	{
		Resource resource = Resource.Load(prefab);
		if (!resource || !resource.IsValid())
			return null;

		IEntity part = GetGame().SpawnEntityPrefabLocal(resource, GetOwner().GetWorld());
		if (!part)
			return null;

		vector position[4];
		Math3D.MatrixIdentity4(position);
		position[3] = place;
		part.SetTransform(position);
		GetOwner().AddChild(part, -1, EAddChildFlags.AUTO_TRANSFORM);
		part.SetLocalTransform(position);
		return part;
	}

	//------------------------------------------------------------------------------------------------
	protected void ShowReflectors(bool show)
	{
		m_bNoReflectors = !show;
		vector position[4];
		foreach (Andx_UnimogBeacon beacon : m_aBeacons)
		{
			if (beacon.m_Reflector)
				SCR_EntityHelper.DeleteEntityAndChildren(beacon.m_Reflector);

			if (!show)
				continue;

			beacon.m_Reflector = Attach(m_sReflector, beacon.m_vPlace);
			if (!beacon.m_Reflector)
				continue;

			Math3D.AnglesToMatrix(Vector(beacon.m_fPhase, 0, 0), position);
			position[3] = beacon.m_vPlace;
			beacon.m_Reflector.SetLocalTransform(position);
		}
	}

	//------------------------------------------------------------------------------------------------
	protected void StartBeacons()
	{
		m_bTurning = true;
		foreach (Andx_UnimogBeacon beacon : m_aBeacons)
		{
			beacon.m_Dome = Attach(m_sDome, beacon.m_vPlace);
			beacon.m_Beam = Attach(m_sBeam, beacon.m_vPlace);
			// with shadows, or it would shine through the roof into cab and box
			beacon.m_Light = LightEntity.CreateLight(LightType.SPOT, LightFlags.CASTSHADOW, BEAM_RADIUS, Color.FromRGBA(m_vColour[0], m_vColour[1], m_vColour[2], 255), BEAM_BRIGHTNESS, GetOwner().CoordToParent(beacon.m_vPlace));
			if (beacon.m_Light)
			{
				beacon.m_Light.SetConeAngle(50);
				beacon.m_Light.SetLensFlareType(LightLensFlareType.Disabled);
				GetOwner().AddChild(beacon.m_Light, -1, EAddChildFlags.AUTO_TRANSFORM);
			}
		}

		GetGame().GetCallqueue().CallLater(Turn, 0, true);
		Turn();
	}

	//------------------------------------------------------------------------------------------------
	protected void StopBeacons()
	{
		m_bTurning = false;
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Turn);

		foreach (Andx_UnimogBeacon beacon : m_aBeacons)
		{
			SCR_EntityHelper.DeleteEntityAndChildren(beacon.m_Dome);
			SCR_EntityHelper.DeleteEntityAndChildren(beacon.m_Beam);
			if (beacon.m_Light)
				delete beacon.m_Light;
		}
	}

	//------------------------------------------------------------------------------------------------
	//! By the clock of the world, so that all turn at their own pace however many pictures per second a computer draws
	protected void Turn()
	{
		float minutes = GetOwner().GetWorld().GetWorldTime() / 60000;
		vector position[4];
		foreach (Andx_UnimogBeacon beacon : m_aBeacons)
		{
			float turns = beacon.m_fPhase / 360 + minutes * beacon.m_fPace;
			vector angles = Vector((turns - Math.Floor(turns)) * 360, 0, 0);
			Math3D.AnglesToMatrix(angles, position);
			position[3] = beacon.m_vPlace;
			if (beacon.m_Reflector)
				beacon.m_Reflector.SetLocalTransform(position);

			if (beacon.m_Beam)
				beacon.m_Beam.SetLocalTransform(position);

			if (!beacon.m_Light)
				continue;

			// the light stands before the dome, a little downwards, so that it reaches the ground and what stands around
			angles[1] = -4;
			Math3D.AnglesToMatrix(angles, position);
			position[3] = beacon.m_vPlace + Vector(0, 0.06, 0) + position[2] * 0.12;
			beacon.m_Light.SetLocalTransform(position);
		}
	}

	//------------------------------------------------------------------------------------------------
	protected void ShowRoom(Andx_EUnimogRoomLight light)
	{
		m_eShown = light;
		if (m_Room)
			SCR_EntityHelper.DeleteEntityAndChildren(m_Room);

		foreach (LightEntity lamp : m_aRoomLights)
		{
			if (lamp)
				delete lamp;
		}

		m_aRoomLights.Clear();
		if (light == Andx_EUnimogRoomLight.Off)
			return;

		ResourceName glow = m_sRoomWhite;
		Color colour = Color.FromRGBA(255, 244, 222, 255);
		float brightness = WHITE_BRIGHTNESS;
		if (light == Andx_EUnimogRoomLight.Blackout)
		{
			glow = m_sRoomBlackout;
			colour = Color.FromRGBA(70, 110, 255, 255);
			brightness = BLACKOUT_BRIGHTNESS;
		}

		m_Room = Attach(glow, vector.Zero);
		array<vector> places = {m_vLampFront, m_vLampRear}; // a list of points in the prefab is read wrongly
		foreach (vector place : places)
		{
			LightEntity lamp = LightEntity.CreateLight(LightType.POINT, LightFlags.CASTSHADOW, ROOM_RADIUS, colour, brightness, GetOwner().CoordToParent(place));
			if (!lamp)
				continue;

			GetOwner().AddChild(lamp, -1, EAddChildFlags.AUTO_TRANSFORM);
			lamp.SetOrigin(GetOwner().CoordToParent(place)); // attaching has moved it
			lamp.SetLensFlareType(LightLensFlareType.Disabled);
			m_aRoomLights.Insert(lamp);

			vector middle = place - Vector(0, 0.9, 0);
			LightEntity fill = LightEntity.CreateLight(LightType.POINT, 0, FILL_RADIUS, colour, brightness * FILL, GetOwner().CoordToParent(middle));
			if (!fill)
				continue;

			GetOwner().AddChild(fill, -1, EAddChildFlags.AUTO_TRANSFORM);
			fill.SetOrigin(GetOwner().CoordToParent(middle));
			fill.SetLensFlareType(LightLensFlareType.Disabled);
			m_aRoomLights.Insert(fill);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! Asks regularly: a wreck goes dark and silent, a repaired one does not have to be switched on again
	protected void Check(IEntity owner)
	{
		if (owner)
			Show();
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (GetGame().InPlayMode() && !System.IsConsoleApp())
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		if (m_bTurning)
			StopBeacons();
		Sound(false);
		if (!m_bNoReflectors)
			ShowReflectors(false);
		if (m_eShown != Andx_EUnimogRoomLight.Off)
			ShowRoom(Andx_EUnimogRoomLight.Off);

		super.OnDelete(owner);
	}
}

//! Driver and co-driver switch the beacons
class Andx_UnimogBeaconAction : ScriptedUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!character || !character.IsInVehicle() || Andx_UnimogPartComponent.IsWreck(GetOwner()))
			return false;

		BaseCompartmentSlot seat = character.GetCompartmentAccessComponent().GetCompartment();
		return seat && seat.GetOwner().GetRootParent() == GetOwner().GetRootParent() && seat.GetCompartmentSection() == 0;
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(pOwnerEntity);
		if (lamps)
			lamps.SetBeacons(!lamps.AreBeaconsOn());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(GetOwner());
		if (!lamps)
			return false;

		outName = string.Format("Switch %1 on", lamps.GetBeaconName());
		if (lamps.AreBeaconsOn())
			outName = string.Format("Switch %1 off", lamps.GetBeaconName());

		return true;
	}
}

//! Driver and co-driver switch the siren, with or without the blue lights
class Andx_UnimogSirenAction : Andx_UnimogBeaconAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(GetOwner());
		return lamps && lamps.HasSiren() && super.CanBeShownScript(user);
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(pOwnerEntity);
		if (lamps)
			lamps.SetSiren(!lamps.IsSirenOn());
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(GetOwner());
		if (!lamps)
			return false;

		outName = "Switch siren on";
		if (lamps.IsSirenOn())
			outName = "Switch siren off";

		return true;
	}
}

//! Lamps in the box: white, blackout, off, one after the other
class Andx_UnimogRoomLightAction : ScriptedUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return !Andx_UnimogPartComponent.IsWreck(GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(pOwnerEntity);
		if (lamps)
			lamps.SetRoom((lamps.GetRoom() + 1) % 3);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(GetOwner());
		if (!lamps)
			return false;

		switch (lamps.GetRoom())
		{
			case Andx_EUnimogRoomLight.Off:
				outName = "Room light: white";
				break;
			case Andx_EUnimogRoomLight.White:
				outName = "Room light: blackout";
				break;
			default:
				outName = "Room light: off";
		}

		return true;
	}
}

//! Saved games: beacons, room light and siren
class Andx_UnimogLampsComponentSerializer : ScriptedComponentSerializer
{
	//------------------------------------------------------------------------------------------------
	override static typename GetTargetType()
	{
		return Andx_UnimogLampsComponent;
	}

	//------------------------------------------------------------------------------------------------
	override protected ESerializeResult Serialize(notnull IEntity owner, notnull GenericComponent component, notnull SaveContext context)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Cast(component);
		bool beacons = lamps.AreBeaconsOn();
		int room = lamps.GetRoom();
		bool siren = lamps.IsSirenOn();
		context.WriteValue("version", 1);
		context.WriteValue("beacons", beacons);
		context.WriteValue("room", room);
		context.WriteValue("siren", siren);
		return ESerializeResult.OK;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Deserialize(notnull IEntity owner, notnull GenericComponent component, notnull LoadContext context)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Cast(component);
		int version;
		context.ReadValue("version", version);
		bool beacons;
		if (context.ReadValue("beacons", beacons))
			lamps.SetBeacons(beacons);

		int room;
		if (context.ReadValue("room", room))
			lamps.SetRoom(room);

		bool siren; // not in saves from before 1.3.0
		if (context.ReadValue("siren", siren))
			lamps.SetSiren(siren);

		return true;
	}
}
