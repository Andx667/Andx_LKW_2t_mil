//! Game Master, properties of a Unimog: emblem on the white discs
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogEmblemEditorAttribute : SCR_BaseFloatValueHolderEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	//! \return the vehicle behind an entry of the editor, null for everything else and for wrecks
	static IEntity GetVehicle(Managed item)
	{
		SCR_EditableEntityComponent editable = SCR_EditableEntityComponent.Cast(item);
		if (!editable || !editable.GetOwner() || Andx_UnimogPartComponent.IsWreck(editable.GetOwner()))
			return null;

		return editable.GetOwner();
	}

	//------------------------------------------------------------------------------------------------
	static Andx_UnimogMarkingsComponent GetMarkings(Managed item)
	{
		IEntity vehicle = GetVehicle(item);
		if (!vehicle)
			return null;

		return Andx_UnimogMarkingsComponent.Cast(vehicle.FindComponent(Andx_UnimogMarkingsComponent));
	}

	//------------------------------------------------------------------------------------------------
	//! Only ambulances carry one
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogMarkingsComponent markings = GetMarkings(item);
		if (!markings || !Andx_UnimogAmbulanceComponent.Get(markings.GetOwner()))
			return null;

		return SCR_BaseEditorAttributeVar.CreateInt(markings.GetEmblem());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogMarkingsComponent markings = GetMarkings(item);
		if (var && markings)
			markings.SetEmblem(var.GetInt());
	}
}

//! Game Master, properties of a Unimog ambulance: how far it heals
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogHealingEditorAttribute : SCR_BaseFloatValueHolderEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogAmbulanceComponent ambulance = Andx_UnimogAmbulanceComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!ambulance)
			return null;

		return SCR_BaseEditorAttributeVar.CreateInt(ambulance.GetHealing());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogAmbulanceComponent ambulance = Andx_UnimogAmbulanceComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (var && ambulance)
			ambulance.SetHealing(var.GetInt());
	}
}

//! Game Master, properties of a Unimog: tape over the number plates
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogTapeEditorAttribute : SCR_BaseEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogMarkingsComponent markings = Andx_UnimogEmblemEditorAttribute.GetMarkings(item);
		if (!markings)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(markings.IsPlateTaped());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogMarkingsComponent markings = Andx_UnimogEmblemEditorAttribute.GetMarkings(item);
		if (var && markings)
			markings.SetPlateTaped(var.GetBool());
	}
}

//! Game Master, properties of a Unimog: blue or orange beacons
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogBeaconEditorAttribute : SCR_BaseEditorAttribute
{
	[Attribute("blue lights", UIWidgets.EditBox, "Only for vehicles whose beacons are called this, the text differs")]
	protected string m_sBeacons;

	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!lamps || lamps.GetBeaconName() != m_sBeacons)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(lamps.AreBeaconsOn());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (var && lamps && lamps.GetBeaconName() == m_sBeacons)
			lamps.SetBeacons(var.GetBool());
	}
}

//! Game Master, properties of a Unimog with a siren
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogSirenEditorAttribute : SCR_BaseEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!lamps || !lamps.HasSiren())
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(lamps.IsSirenOn());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogLampsComponent lamps = Andx_UnimogLampsComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (var && lamps)
			lamps.SetSiren(var.GetBool());
	}
}

//! Game Master, properties of a Unimog ambulance: benches or stretchers
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogSeatingEditorAttribute : SCR_BaseFloatValueHolderEditorAttribute
{
	[Attribute("2", UIWidgets.EditBox, "Only for vehicles with this many patient sides, the choices differ")]
	protected int m_iSides;

	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!seating || seating.GetSides() != m_iSides)
			return null;

		return SCR_BaseEditorAttributeVar.CreateInt(seating.GetSeated());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogSeatingComponent seating = Andx_UnimogSeatingComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (var && seating && seating.GetSides() == m_iSides)
			seating.SetSeated(var.GetInt());
	}
}

//! Game Master, properties of a Unimog flatbed: canvas
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogCanvasEditorAttribute : SCR_BaseFloatValueHolderEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	//! \return 0 taken down, 1 up with open rear, 2 closed all round, 3 at least one side rolled up
	protected int Read(notnull Andx_UnimogCanvasComponent canvas)
	{
		if (!canvas.IsFitted())
			return 0;

		if (canvas.IsSideUp(Andx_UnimogCanvasComponent.LEFT) || canvas.IsSideUp(Andx_UnimogCanvasComponent.RIGHT))
			return 3;

		if (canvas.IsFlapClosed())
			return 2;

		return 1;
	}

	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!canvas)
			return null;

		return SCR_BaseEditorAttributeVar.CreateInt(Read(canvas));
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!var || !canvas || var.GetInt() == Read(canvas))
			return;

		int state = var.GetInt();
		if (state == 0)
			canvas.SetFitted(false);
		else
			canvas.Set(true, state == 3, state == 3, state == 2);
	}
}

//! Game Master, properties of a Unimog flatbed: olive or camouflaged canvas
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogCamouflageEditorAttribute : SCR_BaseEditorAttribute
{
	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!canvas)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(canvas.IsCamouflaged());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogCanvasComponent canvas = Andx_UnimogCanvasComponent.Get(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (var && canvas)
			canvas.SetCamouflaged(var.GetBool());
	}
}

//! Game Master, properties of command post and workshop: set up or packed up
[BaseContainerProps(), SCR_BaseEditorAttributeCustomTitle()]
class Andx_UnimogStationEditorAttribute : SCR_BaseEditorAttribute
{
	[Attribute("command post", UIWidgets.EditBox, "Only for vehicles whose station is called this, the text differs")]
	protected string m_sStation;

	//------------------------------------------------------------------------------------------------
	override SCR_BaseEditorAttributeVar ReadVariable(Managed item, SCR_AttributesManagerEditorComponent manager)
	{
		Andx_UnimogStationComponent station = Andx_UnimogStationComponent.GetStation(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (!station || station.GetName() != m_sStation)
			return null;

		return SCR_BaseEditorAttributeVar.CreateBool(station.IsSetUp());
	}

	//------------------------------------------------------------------------------------------------
	override void WriteVariable(Managed item, SCR_BaseEditorAttributeVar var, SCR_AttributesManagerEditorComponent manager, int playerID)
	{
		Andx_UnimogStationComponent station = Andx_UnimogStationComponent.GetStation(Andx_UnimogEmblemEditorAttribute.GetVehicle(item));
		if (var && station && station.GetName() == m_sStation)
			station.SetUp(var.GetBool());
	}
}
