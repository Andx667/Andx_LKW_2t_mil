[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Workshop on the bed: tailgate, door, ladder, lamp and generator")]
class Andx_UnimogWorkshopComponentClass : Andx_UnimogStationComponentClass
{
}

//! Order: the tailgate folds down, the door swings right round to the wall, the ladder slides out over the edge and tilts down. Packing up runs backwards.
//! Only for the eye: the truck repairs in either state, like the game's own.
class Andx_UnimogWorkshopComponent : Andx_UnimogStationComponent
{
	[Attribute("0 0 0", UIWidgets.EditBox, "Upper end of the ladder at the edge of the bed")]
	protected vector m_vLadder;

	protected static const float SET_UP_TIME = 6; // seconds
	protected static const float DOOR_ANGLE = -168;
	protected static const float DOOR_START = 0.2; // shares of the time: the tailgate is down by then
	protected static const float DOOR_OPEN = 0.5;
	protected static const float LADDER_START = 0.45;
	protected static const float LADDER_OUT = 0.8;
	protected static const float LADDER_LEAN = 50; // degrees between lying flat and standing
	protected static const vector LADDER_INSIDE = "0 0.12 1.75"; // from the edge of the bed to where it lies during the drive
	protected static const string GATE = "Unimog_Flatbed_Gate"; // signal

	//------------------------------------------------------------------------------------------------
	override string GetName()
	{
		return "workshop";
	}

	//------------------------------------------------------------------------------------------------
	override protected float GetSetUpTime()
	{
		return SET_UP_TIME;
	}

	//------------------------------------------------------------------------------------------------
	override protected bool Place()
	{
		if (!IsFilled("Workshop_Door") || !IsFilled("Workshop_Step"))
			return false;

		bool shown = m_fSet > 0;
		Andx_UnimogSignalsComponent.Set(GetOwner(), GATE, shown);
		Show("Workshop_Glow", shown);

		vector door[4];
		Turn(DOOR_ANGLE * Way(DOOR_START, DOOR_OPEN), m_vHinge, door);
		Slot("Workshop_Door").OverrideTransformLS(door);

		Show("Workshop_Step", shown);
		float flat = 1 - Way(LADDER_OUT, 1);
		float lean = LADDER_LEAN * Math.DEG2RAD * flat;
		vector inside = LADDER_INSIDE;
		vector ladder[4];
		ladder[0] = "1 0 0";
		ladder[1] = Vector(0, Math.Cos(lean), Math.Sin(lean));
		ladder[2] = Vector(0, -Math.Sin(lean), Math.Cos(lean));
		ladder[3] = m_vLadder + Vector(0, inside[1] * flat, inside[2] * (1 - Way(LADDER_START, LADDER_OUT)));
		Slot("Workshop_Step").OverrideTransformLS(ladder);
		return true;
	}
}
