[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Moves the door bones with the state of the crew doors")]
class Andx_UnimogDoorComponentClass : ScriptComponentClass
{
}

//! The game opens and closes the doors for getting in and out. This passes their state on to the door animations.
class Andx_UnimogDoorComponent : ScriptComponent
{
	[Attribute("", UIWidgets.Auto, "One animation signal per crew door, in the order of the door list")]
	protected ref array<string> m_aSignals;

	protected BaseCompartmentManagerComponent m_Doors;
	protected SignalsManagerComponent m_Signals;
	protected ref array<int> m_aSignalIds = {};

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		SetEventMask(owner, EntityEvent.INIT);
	}

	//------------------------------------------------------------------------------------------------
	override void EOnInit(IEntity owner)
	{
		m_Doors = BaseCompartmentManagerComponent.Cast(owner.FindComponent(BaseCompartmentManagerComponent));
		m_Signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		if (!m_Doors || !m_Signals || !GetGame().InPlayMode())
			return;

		foreach (string signal : m_aSignals)
			m_aSignalIds.Insert(m_Signals.AddOrFindSignal(signal));
		GetGame().GetCallqueue().CallLater(Tick, 0, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Tick);

		super.OnDelete(owner);
	}

	//------------------------------------------------------------------------------------------------
	//! By timer, not EOnFrame: the engine does not call that on clients for vehicles they do not simulate
	protected void Tick(IEntity owner)
	{
		if (!owner)
			return;

		foreach (int door, int signal : m_aSignalIds)
			m_Signals.SetSignalValue(signal, m_Doors.IsDoorOpen(door));
	}
}
