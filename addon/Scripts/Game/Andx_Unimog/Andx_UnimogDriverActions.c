//! Switches on the dashboard are for the driver. The game offers them to every seat of the same section, and different sections
//! would stop the crew from changing seats.
class Andx_UnimogDriver
{
	//------------------------------------------------------------------------------------------------
	//! \return true if the user sits in the driver's seat of the vehicle that owns the action
	static bool IsDriver(IEntity user, notnull IEntity owner)
	{
		ChimeraCharacter character = ChimeraCharacter.Cast(user);
		if (!character || !character.IsInVehicle())
			return false;

		CompartmentAccessComponent access = character.GetCompartmentAccessComponent();
		if (!access)
			return false;

		PilotCompartmentSlot seat = PilotCompartmentSlot.Cast(access.GetCompartment());
		return seat && seat.GetOwner().GetRootParent() == owner.GetRootParent();
	}
}

class Andx_UnimogLightsAction : SCR_LightsPresenceUserAction
{
	//------------------------------------------------------------------------------------------------
	//! The headlamps are under their caps while the window covers are fitted
	override bool CanBePerformedScript(IEntity user)
	{
		if (!Andx_UnimogWindowCoversComponent.AreFitted(GetOwner()))
			return super.CanBePerformedScript(user);

		SetCannotPerformReason("Remove the window covers first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! The switch has one position for blackout and one for normal lights
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		super.PerformAction(pOwnerEntity, pUserEntity);

		BaseLightManagerComponent lights = GetLightManager();
		if (lights && RplSession.Mode() != RplMode.Client && lights.GetLightsState(ELightType.Presence))
			lights.SetLightsState(ELightType.SearchLight, false);
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_UnimogDriver.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_UnimogHighBeamAction : SCR_LightsHiBeamsUserAction
{
	//------------------------------------------------------------------------------------------------
	//! The headlamps are under their caps while the window covers are fitted
	override bool CanBePerformedScript(IEntity user)
	{
		if (!Andx_UnimogWindowCoversComponent.AreFitted(GetOwner()))
			return super.CanBePerformedScript(user);

		SetCannotPerformReason("Remove the window covers first");
		return false;
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_UnimogDriver.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}

class Andx_UnimogHazardAction : SCR_LightsHazardUserAction
{
	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return Andx_UnimogDriver.IsDriver(user, GetOwner()) && super.CanBeShownScript(user);
	}
}
