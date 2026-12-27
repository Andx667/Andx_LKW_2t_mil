//! Switches the blackout lights: white cross at the rear, for the next vehicle in a convoy. Normal lights go out.
//! They use the game's search light type, which nothing else on the vehicle needs.
class Andx_UnimogBlackoutAction : ScriptedUserAction
{
	protected BaseLightManagerComponent m_Lights;

	//------------------------------------------------------------------------------------------------
	override void Init(IEntity pOwnerEntity, GenericComponent pManagerComponent)
	{
		m_Lights = BaseLightManagerComponent.Cast(pOwnerEntity.FindComponent(BaseLightManagerComponent));
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBeShownScript(IEntity user)
	{
		return m_Lights && Andx_UnimogDriver.IsDriver(user, GetOwner());
	}

	//------------------------------------------------------------------------------------------------
	override bool CanBroadcastScript()
	{
		return false;
	}

	//------------------------------------------------------------------------------------------------
	//! The server switches the lights, the light manager replicates them
	override void PerformAction(IEntity pOwnerEntity, IEntity pUserEntity)
	{
		if (!m_Lights)
			return;

		bool on = !m_Lights.GetLightsState(ELightType.SearchLight);
		if (on)
		{
			m_Lights.SetLightsState(ELightType.HiBeam, false);
			m_Lights.SetLightsState(ELightType.Presence, false);
		}

		m_Lights.SetLightsState(ELightType.SearchLight, on);
	}

	//------------------------------------------------------------------------------------------------
	override bool GetActionNameScript(out string outName)
	{
		if (m_Lights && m_Lights.GetLightsState(ELightType.SearchLight))
			outName = "Switch blackout lights off";
		else
			outName = "Switch blackout lights on";

		return true;
	}
}
