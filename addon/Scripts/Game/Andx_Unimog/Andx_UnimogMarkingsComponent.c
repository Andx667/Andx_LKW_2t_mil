enum Andx_EUnimogSymbol
{
	None,
	Frame,
	Medical,
	MedicalCentre,
	Transport,
	Supply,
	Signals,
	Engineers,
	Infantry,
	MechInfantry,
	Armour,
	Recon,
	Artillery,
	Headquarters,
	Maintenance,
	FDGOUltras
}

enum Andx_EUnimogEmblem
{
	Crystal,
	Cross,
	None
}

[ComponentEditorProps(category: "Andx/LKW 2t mil", description: "Emblem, number plate and tactical sign, editable per vehicle in the World Editor")]
class Andx_UnimogMarkingsComponentClass : Andx_CoreMarkingsComponentClass
{
}

//! Number plate and tactical sign from Andx Core, with the symbols of the LKW 2t mil and the emblem.
//! It sits on the truck and also serves the attached parts with an Andx_UnimogPartComponent: box and doors carry emblems and a sign.
class Andx_UnimogMarkingsComponent : Andx_CoreMarkingsComponent
{
	[Attribute(defvalue: "0", uiwidget: UIWidgets.ComboBox, desc: "Emblem on white discs: red crystal, red cross or none", enumType: Andx_EUnimogEmblem, category: "Emblem"), RplProp(onRplName: "OnMarkingsChanged")]
	protected Andx_EUnimogEmblem m_eEmblem;

	[Attribute(defvalue: "3", uiwidget: UIWidgets.ComboBox, desc: "Symbol in the frame", enumType: Andx_EUnimogSymbol, category: "Tactical sign")]
	protected Andx_EUnimogSymbol m_eSymbol;

	//------------------------------------------------------------------------------------------------
	override protected string GetSymbol()
	{
		return typename.EnumToString(Andx_EUnimogSymbol, m_eSymbol);
	}

	//------------------------------------------------------------------------------------------------
	override protected ResourceName GetMaterial(string key)
	{
		return Andx_UnimogSignTable.Get(key);
	}

	//------------------------------------------------------------------------------------------------
	override protected string GetMore(notnull array<string> slots)
	{
		if (m_eEmblem == Andx_EUnimogEmblem.None)
			return Remap(slots, "Emblem", "Sign_Blank");

		return Remap(slots, "Emblem", "Emblem_" + typename.EnumToString(Andx_EUnimogEmblem, m_eEmblem));
	}

	//------------------------------------------------------------------------------------------------
	Andx_EUnimogEmblem GetEmblem()
	{
		return m_eEmblem;
	}

	//------------------------------------------------------------------------------------------------
	//! Server: red crystal, red cross or none, for everybody
	void SetEmblem(Andx_EUnimogEmblem emblem)
	{
		if (emblem == m_eEmblem)
			return;

		m_eEmblem = emblem;
		Replication.BumpMe();
		OnMarkingsChanged();
	}

	//------------------------------------------------------------------------------------------------
	//! A part that was attached or restored asks its truck for its markings
	static void Mark(notnull IEntity part)
	{
		Andx_UnimogMarkingsComponent markings = Andx_UnimogMarkingsComponent.Cast(part.GetRootParent().FindComponent(Andx_UnimogMarkingsComponent));
		if (markings)
			markings.Apply(part);
	}

	//------------------------------------------------------------------------------------------------
	//! The truck and everything attached to it that carries markings
	override protected void ApplyAll(notnull IEntity owner)
	{
		Apply(owner);
		for (IEntity child = owner.GetChildren(); child; child = child.GetSibling())
		{
			if (child.FindComponent(Andx_UnimogPartComponent))
				Apply(child);
		}
	}

	//------------------------------------------------------------------------------------------------
	//! For players who join later
	override bool RplSave(ScriptBitWriter writer)
	{
		super.RplSave(writer);
		writer.WriteInt(m_eEmblem);
		return true;
	}

	//------------------------------------------------------------------------------------------------
	override bool RplLoad(ScriptBitReader reader)
	{
		int emblem;
		if (!super.RplLoad(reader) || !reader.ReadInt(emblem))
			return false;

		if (emblem != m_eEmblem)
		{
			m_eEmblem = emblem;
			OnMarkingsChanged();
		}

		return true;
	}
}
