import React, { useState } from 'react';
import MindMapViewer from './MindMapViewer';

const schemaCache = new Map();

const SOURCE_OPTIONS = [
  {
    value: 'lesson',
    label: 'Întreaga lecție',
    description: 'Explorează ideile principale ale lecției.'
  },
  {
    value: 'concept',
    label: 'Un concept specific',
    description: 'Înțelege mai bine o noțiune dificilă.'
  },
  {
    value: 'custom',
    label: 'Un text propriu',
    description: 'Transformă propriul material într-o hartă.'
  }
];

const SCHEMA_OPTIONS = [
  {
    value: 'simple',
    label: 'Simplificată',
    description: 'Doar informațiile esențiale.'
  },
  {
    value: 'detailed',
    label: 'Detaliată',
    description: 'Mai multe concepte și explicații.'
  },
  {
    value: 'examples',
    label: 'Cu exemple',
    description: 'Înțelege conceptele prin exemple.'
  }
];

export default function SchemaGenerator({ lessonId }) {

  const [mode, setMode] = useState('lesson');
  const [schemaType, setSchemaType] = useState('simple');

  const [concept, setConcept] = useState('');
  const [customText, setCustomText] = useState('');

  const [schema, setSchema] = useState(null);
  const [showSchema, setShowSchema] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const [generatedSettings, setGeneratedSettings] = useState(null);
  const [generationVersion, setGenerationVersion] = useState(0);


  // Check whether the current generation settings have changed
  const getSettingsKey = () => {

    return JSON.stringify({
      lessonId: mode === 'custom' ? null : lessonId,
      mode,
      schemaType,
      concept: mode === 'concept' ? concept.trim() : '',
      customText: mode === 'custom' ? customText.trim() : ''
    });

  };


  // Check whether the form is valid
  const isFormValid = () => {

    if (mode === 'lesson') {
      return Boolean(lessonId);
    }

    if (mode === 'concept') {
      return (
        Boolean(lessonId) &&
        concept.trim().length > 0 &&
        concept.trim().length <= 200
      );
    }

    if (mode === 'custom') {
      return (
        customText.trim().length > 0 &&
        customText.trim().length <= 20000
      );
    }

    return false;

  };


  // Generate personalized mind map
  const handleGenerate = async (forceNew = false) => {

    if (loading) {
      return;
    }

    setError(null);

    if (!isFormValid()) {

      setError(
        'Completează informațiile necesare pentru a crea harta.'
      );

      return;

    }

    const settingsKey = getSettingsKey();

    const selectedSource = SOURCE_OPTIONS.find(
      option => option.value === mode
    );

    const selectedType = SCHEMA_OPTIONS.find(
      option => option.value === schemaType
    );

    const settings = {
      key: settingsKey,
      source: selectedSource.label,
      type: selectedType.label,
      concept: mode === 'concept' ? concept.trim() : ''
    };


    // Reuse cached mind map when available
    if (!forceNew && mode !== 'custom' &&
        schemaCache.has(settingsKey)) {

      setSchema(schemaCache.get(settingsKey));
      setGeneratedSettings(settings);
      setGenerationVersion(previous => previous + 1);
      setShowSchema(true);

      return;

    }

    setLoading(true);

    try {

      const requestBody = {
        mode: mode,
        schema_type: schemaType
      };

      if (mode !== 'custom') {
        requestBody.lesson_id = lessonId;
      }

      if (mode === 'concept') {
        requestBody.concept = concept.trim();
      }

      if (mode === 'custom') {
        requestBody.custom_text = customText.trim();
      }


      // Send generation request to backend
      const response = await fetch('/api/ai/generate-schema', {

        method: 'POST',

        headers: {
          'Content-Type': 'application/json'
        },

        body: JSON.stringify(requestBody)

      });


      // Handle API errors
      if (!response.ok) {

        if (response.status === 400) {

          throw new Error(
            'Verifică informațiile introduse și încearcă din nou.'
          );

        }

        if (response.status === 404) {

          throw new Error(
            'Lecția nu a fost găsită.'
          );

        }

        throw new Error(
          'Harta nu a putut fi generată. Încearcă din nou.'
        );

      }


      const data = await response.json();


      // Validate response
      if (
        !data.success ||
        !Array.isArray(data.nodes) ||
        !data.nodes.length ||
        !Array.isArray(data.edges)
      ) {

        throw new Error(
          'Nu am putut crea harta. Încearcă un concept diferit, ' +
          'un material mai complet sau un alt tip de hartă.'
        );

      }


      const generatedSchema = {
        title: data.title,
        nodes: data.nodes,
        edges: data.edges
      };


      // Cache lesson and concept maps only
      if (mode !== 'custom') {

        schemaCache.set(settingsKey, generatedSchema);

        // Limit cache size
        if (schemaCache.size > 20) {

          const oldestKey = schemaCache.keys().next().value;

          schemaCache.delete(oldestKey);

        }

      }


      setSchema(generatedSchema);
      setGeneratedSettings(settings);

      setGenerationVersion(previous => previous + 1);

      setShowSchema(true);

    } catch (error) {

      setError(
        error.message ||
        'Harta nu a putut fi generată. Încearcă din nou.'
      );

    } finally {

      setLoading(false);

    }

  };


  const settingsChanged =
    generatedSettings &&
    generatedSettings.key !== getSettingsKey();


  // Reset error when changing settings
  const handleModeChange = (value) => {

    setMode(value);
    setError(null);

  };


  const handleTypeChange = (value) => {

    setSchemaType(value);
    setError(null);

  };


  return (

    <section
      className="card"
      aria-label="Harta ideilor generată cu AI"
    >

      {/* Header */}

      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '12px'
      }}>

        <h3 style={{
          fontSize: '1.25rem',
          fontWeight: 700
        }}>

          Harta ideilor

        </h3>

        {schema && (

          <button
            type="button"
            className="btn btn-secondary"
            disabled={loading}
            aria-expanded={showSchema}
            onClick={() => setShowSchema(previous => !previous)}
          >

            {showSchema
              ? 'Ascunde harta'
              : 'Afișează harta'}

          </button>

        )}

      </div>


      {/* Description */}

      <p style={{
        color: 'var(--text-muted)',
        fontSize: '0.9rem',
        marginTop: '12px',
        marginBottom: '24px'
      }}>

        Transformă informațiile în idei conectate
        și explorează-le în ritmul tău.

      </p>


      {/* Personalization settings */}

      <div style={{
        padding: '20px',
        backgroundColor: 'var(--bg-primary)',
        border: '1px solid var(--border-color)',
        borderRadius: '16px'
      }}>


        {/* Source selection */}

        <fieldset
          disabled={loading}
          style={{
            border: 'none',
            padding: 0,
            margin: 0,
            minWidth: 0
          }}
        >

          <legend style={{
            fontWeight: 700,
            fontSize: '1.1rem',
            marginBottom: '16px'
          }}>

            Ce vrei să înțelegi?

          </legend>


          <div style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '10px'
          }}>

            {SOURCE_OPTIONS.map(option => (

              <label
                key={option.value}
                className={
                  `option-label ${
                    mode === option.value ? 'selected' : ''
                  }`
                }
                style={{
                  alignItems: 'center',
                  padding: '14px'
                }}
              >

                <input
                  type="radio"
                  name={`mindmap-source-${lessonId}`}
                  value={option.value}
                  checked={mode === option.value}
                  onChange={() => handleModeChange(option.value)}
                />


                <div>

                  <strong>

                    {option.label}

                  </strong>

                  <p style={{
                    fontSize: '0.85rem',
                    color: 'var(--text-muted)',
                    marginTop: '5px',
                    lineHeight: 1.6
                  }}>

                    {option.description}

                  </p>

                </div>

              </label>

            ))}

          </div>

        </fieldset>


        {/* Specific concept input */}

        {mode === 'concept' && (

          <div style={{ marginTop: '20px' }}>

            <label
              htmlFor={`mindmap-concept-${lessonId}`}
              style={{
                display: 'block',
                fontWeight: 700,
                marginBottom: '10px'
              }}
            >

              Ce concept nu ai înțeles?

            </label>


            <input
              id={`mindmap-concept-${lessonId}`}
              type="text"
              value={concept}
              maxLength={200}
              disabled={loading}
              placeholder="Exemplu: Genul neutru"
              onChange={event => {

                setConcept(event.target.value);
                setError(null);

              }}
              style={{
                width: '100%',
                boxSizing: 'border-box',
                padding: '14px',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                backgroundColor: 'var(--neutral-surface, white)',
                color: 'var(--text-main)',
                fontFamily: 'inherit',
                fontSize: '1rem',
                lineHeight: 1.6
              }}
            />


            <p style={{
              fontSize: '0.85rem',
              color: 'var(--text-muted)',
              marginTop: '8px'
            }}>

              Alege un concept din lecția curentă.

            </p>

          </div>

        )}


        {/* Custom educational material */}

        {mode === 'custom' && (

          <div style={{ marginTop: '20px' }}>

            <label
              htmlFor={`mindmap-text-${lessonId}`}
              style={{
                display: 'block',
                fontWeight: 700,
                marginBottom: '10px'
              }}
            >

              Introdu textul pe care vrei să-l înțelegi

            </label>


            <textarea
              id={`mindmap-text-${lessonId}`}
              value={customText}
              maxLength={20000}
              disabled={loading}
              rows={7}
              placeholder="Copiază aici un text din materialul de studiu..."
              onChange={event => {

                setCustomText(event.target.value);
                setError(null);

              }}
              style={{
                width: '100%',
                boxSizing: 'border-box',
                padding: '16px',
                border: '1px solid var(--border-color)',
                borderRadius: '12px',
                backgroundColor: 'var(--neutral-surface, white)',
                color: 'var(--text-main)',
                fontFamily: 'inherit',
                fontSize: '1rem',
                lineHeight: 1.8,
                resize: 'vertical'
              }}
            />


            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '8px',
              marginTop: '8px'
            }}>

              <span style={{
                fontSize: '0.8rem',
                color: 'var(--text-muted)'
              }}>

                Nu introduce nume sau alte date personale.
                Textul este trimis serviciului AI pentru procesare.

              </span>


              <span style={{
                fontSize: '0.8rem',
                color: 'var(--text-muted)'
              }}>

                {customText.length} / 20000

              </span>

            </div>

          </div>

        )}


        {/* Divider */}

        <div style={{
          borderTop: '1px solid var(--border-color)',
          margin: '24px 0'
        }} />


        {/* Map type selection */}

        <fieldset
          disabled={loading}
          style={{
            border: 'none',
            padding: 0,
            margin: 0,
            minWidth: 0
          }}
        >

          <legend style={{
            fontWeight: 700,
            fontSize: '1.1rem',
            marginBottom: '16px'
          }}>

            Cum preferi să înveți?

          </legend>


          <div style={{
            display: 'grid',
            gridTemplateColumns:
              'repeat(auto-fit, minmax(min(100%, 180px), 1fr))',
            gap: '12px'
          }}>

            {SCHEMA_OPTIONS.map(option => (

              <label
                key={option.value}
                className={
                  `option-label ${
                    schemaType === option.value ? 'selected' : ''
                  }`
                }
                style={{
                  display: 'flex',
                  alignItems: 'flex-start',
                  padding: '16px',
                  boxSizing: 'border-box',
                  minWidth: 0
                }}
              >

                <input
                  type="radio"
                  name={`mindmap-type-${lessonId}`}
                  value={option.value}
                  checked={schemaType === option.value}
                  onChange={() => handleTypeChange(option.value)}
                />


                <div style={{ minWidth: 0 }}>

                  <strong>

                    {option.label}

                  </strong>


                  <p style={{
                    fontSize: '0.85rem',
                    color: 'var(--text-muted)',
                    marginTop: '8px',
                    lineHeight: 1.6
                  }}>

                    {option.description}

                  </p>

                </div>

              </label>

            ))}

          </div>

        </fieldset>


        {/* Generate button */}

        <div style={{
          display: 'flex',
          justifyContent: 'center',
          marginTop: '24px'
        }}>

          <button
            type="button"
            className="btn btn-primary"
            disabled={loading || !isFormValid()}
            onClick={() => handleGenerate()}
            style={{
              minWidth: '180px',
              padding: '12px 24px'
            }}
          >

            {loading
              ? 'Se creează harta...'
              : 'Creează harta'}

          </button>

        </div>

      </div>


      {/* Loading */}

      <div role="status" aria-live="polite">

        {loading && (

          <p style={{
            marginTop: '20px',
            textAlign: 'center',
            fontWeight: 600
          }}>

            Se pregătește harta ideilor.

          </p>

        )}

      </div>


      {/* Errors */}

      {error && (

        <div
          role="alert"
          style={{
            marginTop: '16px',
            padding: '14px',
            borderRadius: '12px',
            backgroundColor: 'var(--neutral-surface)',
            border: '1px solid var(--border-color)'
          }}
        >

          {error}

        </div>

      )}


      {/* Generated mind map */}

      {showSchema && schema && (

        <div style={{ marginTop: '24px' }}>


          {/* Generation information */}

          <div style={{
            display: 'flex',
            alignItems: 'center',
            flexWrap: 'wrap',
            gap: '8px',
            marginBottom: '16px'
          }}>

            <span style={{
              fontSize: '0.85rem',
              color: 'var(--text-muted)'
            }}>

              Hartă generată cu AI

            </span>


            {generatedSettings && (

              <>

                <span className="badge">

                  {generatedSettings.source}

                </span>


                <span className="badge">

                  {generatedSettings.type}

                </span>


                {generatedSettings.concept && (

                  <span className="badge">

                    {generatedSettings.concept}

                  </span>

                )}

              </>

            )}

          </div>


          {/* Settings changed notice */}

          {settingsChanged && (

            <p
              role="status"
              style={{
                fontSize: '0.85rem',
                color: 'var(--text-muted)',
                marginBottom: '14px'
              }}
            >

              Ai schimbat preferințele.
              Apasă „Creează harta” pentru a le aplica.

            </p>

          )}


          {/* Interactive mind map */}

          <MindMapViewer
            key={generationVersion}
            scheme={schema}
          />


          {/* Generate another mind map */}

          <div style={{
            display: 'flex',
            justifyContent: 'center',
            marginTop: '20px'
          }}>

            <button
              type="button"
              className="btn btn-secondary"
              disabled={loading || !isFormValid() || settingsChanged}
              onClick={() => handleGenerate(true)}
            >

              Creează o hartă nouă

            </button>

          </div>

        </div>

      )}

    </section>

  );

}