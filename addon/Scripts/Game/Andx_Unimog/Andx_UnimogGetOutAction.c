//! Seats and stretchers in the medical box. The game's animations for getting out end about a metre beside the seat, in the middle
//! of frames and walls, so whoever leaves is put down at the door instead. The key for getting out runs this action as well.
class Andx_UnimogGetOutAction : SCR_GetOutAction
{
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

		Andx_UnimogAmbulanceComponent ambulance = Andx_UnimogAmbulanceComponent.Get(pOwnerEntity);
		if (ambulance)
			ambulance.PassDoor(GetRelevantDoorIndex(pUserEntity));

		access.GetOutVehicle(EGetOutType.TELEPORT, GetRelevantDoorIndex(pUserEntity), ECloseDoorAfterActions.RETURN_TO_PREVIOUS_STATE, false);
	}
}
