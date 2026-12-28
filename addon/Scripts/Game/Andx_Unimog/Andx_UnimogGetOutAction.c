//! Seats and stretchers in the medical box and on the flatbed. The game's animations for getting out end about a metre beside the seat, in the middle
//! of frames and walls, so whoever leaves is put down at the door instead. The key for getting out runs this action as well.
class Andx_UnimogGetOutAction : SCR_GetOutAction
{
	[Attribute("", UIWidgets.EditBox, "Animation signal of the side board next to this seat. While it is down, it is the way out")]
	protected string m_sBoard;

	[Attribute("-1", UIWidgets.EditBox, "Number of the way over this side board in the list of doors")]
	protected int m_iBoardDoor;

	protected static const int DOOR_REAR = 2; // after the two doors of the cab

	//------------------------------------------------------------------------------------------------
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(pUserEntity);
		if (!pOwnerEntity || !character || !GetCompartmentSlot())
			return;

		CharacterControllerComponent controller = character.GetCharacterController();
		CompartmentAccessComponent access = character.GetCompartmentAccessComponent();
		if (!access || !controller || controller.IsUnconscious())
			return;

		int door = GetRelevantDoorIndex(pUserEntity);
		if (!m_sBoard.IsEmpty())
		{
			door = DOOR_REAR;
			if (Andx_UnimogSignalsComponent.IsOn(pOwnerEntity, m_sBoard))
				door = m_iBoardDoor;
		}

		Andx_UnimogAmbulanceComponent ambulance = Andx_UnimogAmbulanceComponent.Get(pOwnerEntity);
		if (ambulance)
			ambulance.PassDoor(door);

		Andx_UnimogCommandPostComponent post = Andx_UnimogCommandPostComponent.Get(pOwnerEntity);
		if (post)
			post.PassDoor();

		access.GetOutVehicle(EGetOutType.TELEPORT, door, ECloseDoorAfterActions.RETURN_TO_PREVIOUS_STATE, false);
	}
}

//! Seats on the flatbed: getting in over the tailgate at any time, over the side board only while it is down
class Andx_UnimogBoardGetInAction : SCR_GetInUserAction
{
	[Attribute("", UIWidgets.EditBox, "Animation signal of the side board next to this seat")]
	protected string m_sBoard;

	[Attribute("", UIWidgets.EditBox, "Action context on this side board")]
	protected string m_sBoardContext;

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		UserActionContext context = GetActiveContext();
		if (context && context.GetContextName() == m_sBoardContext && !Andx_UnimogSignalsComponent.IsOn(GetOwner(), m_sBoard))
			return false;

		return super.CanBeShownScript(user);
	}
}
