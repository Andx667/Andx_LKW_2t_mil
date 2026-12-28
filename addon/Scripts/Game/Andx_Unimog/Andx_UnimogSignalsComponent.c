[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Holds the position of flaps, mirrors and other moving parts on the server and shows it to all players")]
class Andx_UnimogSignalsComponentClass : ScriptComponentClass
{
}

//! The engine's replicated signals take their value from the owner of the vehicle, which is the driver's computer: while somebody
//! sits at the wheel the server cannot change them. So the server keeps the values here, and every computer sets its own signals.
class Andx_UnimogSignalsComponent : ScriptComponent
{
	// three lists of the same length, a signal is added when it is first set
	[RplProp()]
	protected ref array<string> m_aNames = {};

	[RplProp()]
	protected ref array<float> m_aValues = {};

	[RplProp()]
	protected ref array<float> m_aPaces = {}; // per second, 0 at once

	protected ref array<float> m_aShown = {}; // on this computer
	protected SignalsManagerComponent m_Signals;

	//------------------------------------------------------------------------------------------------
	//! Server only.
	//! \param pace how fast the value moves on the players' computers between two messages, per second. 0: at once
	static void Set(IEntity vehicle, string signalName, float value, float pace = 0)
	{
		if (!vehicle || !Replication.IsServer())
			return;

		Andx_UnimogSignalsComponent component = Andx_UnimogSignalsComponent.Cast(vehicle.FindComponent(Andx_UnimogSignalsComponent));
		if (component)
			component.SetValue(signalName, value, pace);
	}

	//------------------------------------------------------------------------------------------------
	//! On every computer: whether a part is open, as this computer sees it
	static bool IsOn(IEntity part, string signalName)
	{
		SignalsManagerComponent signals = SignalsManagerComponent.Cast(part.GetRootParent().FindComponent(SignalsManagerComponent));
		return signals && signals.GetSignalValue(signals.AddOrFindSignal(signalName)) > 0.5;
	}

	//------------------------------------------------------------------------------------------------
	protected void SetValue(string signalName, float value, float pace)
	{
		int index = m_aNames.Find(signalName);
		if (index < 0)
		{
			m_aNames.Insert(signalName);
			m_aValues.Insert(value);
			m_aPaces.Insert(pace);
		}
		else
		{
			if (m_aValues[index] == value)
				return;

			m_aValues[index] = value;
		}

		Replication.BumpMe();
		Show(0);
	}

	//------------------------------------------------------------------------------------------------
	//! A value that this computer has not seen yet is shown at once: the player has just come near
	protected void Show(float seconds)
	{
		if (!m_Signals || m_aValues.Count() != m_aNames.Count() || m_aPaces.Count() != m_aNames.Count())
			return;

		foreach (int i, string signalName : m_aNames)
		{
			float value = m_aValues[i];
			if (i >= m_aShown.Count())
			{
				m_aShown.Insert(value);
			}
			else
			{
				if (m_aShown[i] == value)
					continue;

				float step = m_aPaces[i] * seconds;
				if (m_aPaces[i] > 0 && !Replication.IsServer())
					value = Math.Clamp(value, m_aShown[i] - step, m_aShown[i] + step);

				m_aShown[i] = value;
			}

			m_Signals.SetSignalValue(m_Signals.AddOrFindSignal(signalName), value);
		}
	}

	//------------------------------------------------------------------------------------------------
	override void OnPostInit(IEntity owner)
	{
		super.OnPostInit(owner);
		if (!GetGame().InPlayMode())
			return;

		m_Signals = SignalsManagerComponent.Cast(owner.FindComponent(SignalsManagerComponent));
		if (!Replication.IsServer())
			GetGame().GetCallqueue().CallLater(Tick, 0, true, owner);
	}

	//------------------------------------------------------------------------------------------------
	protected void Tick(IEntity owner)
	{
		if (owner)
			Show(owner.GetWorld().GetTimeSlice());
	}

	//------------------------------------------------------------------------------------------------
	override void OnDelete(IEntity owner)
	{
		if (GetGame() && GetGame().GetCallqueue())
			GetGame().GetCallqueue().Remove(Tick);

		super.OnDelete(owner);
	}
}
