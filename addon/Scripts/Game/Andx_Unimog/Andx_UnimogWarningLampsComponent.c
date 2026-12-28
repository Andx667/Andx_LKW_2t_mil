[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Warning lamps on the instrument panel")]
class Andx_UnimogWarningLampsComponentClass : ScriptComponentClass
{
}

//! Lights the warning lamps that the game's light manager does not know. They are lit as if the ignition was on whenever somebody sits at the wheel.
class Andx_UnimogWarningLampsComponent : ScriptComponent
{
	[Attribute("100", UIWidgets.EditBox, desc: "Brightness of a lit lamp")]
	protected int m_iBrightness;

	protected static const int INTERVAL = 200;
	protected static const string HANDBRAKE = "Warn_Handbrake";
	protected static const string BATTERY = "Warn_Battery";
	protected static const string STOP = "Warn_Stop";
	protected static const string ENGINE_ZONE = "Engine_01";
	protected static const string BATTERY_ZONE = "Battery_01";

	protected CarControllerComponent m_Controller;
	protected SlotManagerComponent m_Slots;
	protected SCR_DamageManagerComponent m_Damage;

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);

		if (GetGame().InPlayMode() && System.IsConsoleApp() == false)
			GetGame().GetCallqueue().CallLater(Check, INTERVAL, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	protected bool Find(notnull IEntity owner)
	{
		if (!m_Slots)
			m_Slots = SlotManagerComponent.Cast(owner.FindComponent(SlotManagerComponent));
		if (!m_Damage)
			m_Damage = SCR_DamageManagerComponent.Cast(owner.FindComponent(SCR_DamageManagerComponent));
		if (!m_Controller)
		{
			BaseVehicleNodeComponent node = BaseVehicleNodeComponent.Cast(owner.FindComponent(BaseVehicleNodeComponent));
			if (node)
				m_Controller = CarControllerComponent.Cast(node.FindComponent(CarControllerComponent));
		}

		return m_Slots && m_Damage && m_Controller;
	}

	//------------------------------------------------------------------------------------------------
	protected bool IsDamaged(string zone)
	{
		HitZone hitZone = m_Damage.GetHitZoneByName(zone);
		return hitZone && hitZone.GetHealthScaled() < 0.5;
	}

	//------------------------------------------------------------------------------------------------
	protected void Check(IEntity owner)
	{
		if (!owner || !Find(owner))
			return;

		PilotCompartmentSlot seat = m_Controller.GetPilotCompartmentSlot();
		bool ignition = !m_Damage.IsDestroyed() && (m_Controller.IsEngineOn() || (seat && seat.GetOccupant()));
		bool standing = !m_Controller.IsEngineOn();

		Set(HANDBRAKE, ignition && m_Controller.GetPersistentHandBrake());
		Set(BATTERY, ignition && (standing || IsDamaged(BATTERY_ZONE)));
		Set(STOP, ignition && IsDamaged(ENGINE_ZONE));
	}

	//------------------------------------------------------------------------------------------------
	protected void Set(string slotName, bool lit)
	{
		EntitySlotInfo slot = m_Slots.GetSlotByName(slotName);
		if (!slot || !slot.GetAttachedEntity())
			return;

		ParametricMaterialInstanceComponent glow = ParametricMaterialInstanceComponent.Cast(slot.GetAttachedEntity().FindComponent(ParametricMaterialInstanceComponent));
		int brightness = 0;
		if (lit)
			brightness = m_iBrightness;

		if (glow && glow.GetEmissiveM() != brightness)
			glow.SetEmissiveMultiplier(brightness);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Check);

		super.OnDelete(owner);
	}
}
