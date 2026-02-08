import { useState } from 'react';
import {
    Display,
    H1,
    H2,
    H3,
    H4,
    Body,
    Small,
    Code,
    Label,
    Button,
    Card,
    CardHeader,
    CardContent,
    CardFooter,
    Input,
    Textarea,
    Badge,
    Pill,
    Spinner,
    Skeleton,
} from '../components/ui';

export function DesignDemo() {
    const [inputValue, setInputValue] = useState('');
    const [isLoading, setIsLoading] = useState(false);

    const handleLoadingDemo = () => {
        setIsLoading(true);
        setTimeout(() => setIsLoading(false), 2000);
    };

    return (
        <div className="min-h-screen bg-surface-dark">
            {/* Header */}
            <header className="border-b border-white/10 bg-surface-darker">
                <div className="container-swiss py-6">
                    <div className="flex items-center justify-between">
                        <div>
                            <H3>Culture Circle</H3>
                            <Small>Design System</Small>
                        </div>
                        <Badge variant="primary">Swiss Style</Badge>
                    </div>
                </div>
            </header>

            <main className="container-swiss py-12 space-y-16">
                {/* Color Palette */}
                <section>
                    <Label className="mb-6 block">Color Palette</Label>
                    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
                        <ColorSwatch color="bg-brand" label="Brand" hex="#0108a3" />
                        <ColorSwatch color="bg-brand-light" label="Brand Light" hex="#3b82f6" />
                        <ColorSwatch color="bg-brand-dark" label="Brand Dark" hex="#010672" />
                        <ColorSwatch color="bg-surface-dark" label="Surface Dark" hex="#0f0f0f" />
                        <ColorSwatch color="bg-surface" label="Surface" hex="#181818" />
                        <ColorSwatch color="bg-surface-light" label="Surface Light" hex="#1e1e1e" />
                        <ColorSwatch color="bg-semantic-success" label="Success" hex="#16a34a" />
                        <ColorSwatch color="bg-semantic-error" label="Error" hex="#dc2626" />
                        <ColorSwatch color="bg-semantic-warning" label="Warning" hex="#eab308" />
                        <ColorSwatch color="bg-semantic-info" label="Info" hex="#3b82f6" />
                    </div>
                </section>

                {/* Typography */}
                <section>
                    <Label className="mb-6 block">Typography Scale</Label>
                    <Card padding="lg">
                        <div className="space-y-6">
                            <Display>Display — Bold headlines</Display>
                            <H1>H1 — Page titles</H1>
                            <H2>H2 — Section headers</H2>
                            <H3>H3 — Card titles</H3>
                            <H4>H4 — Subheadings</H4>
                            <Body>Body — Main text for paragraphs and content. This is the default text style for most content.</Body>
                            <Body variant="secondary">Body Secondary — Subdued text for less important content.</Body>
                            <Small>Small — Labels, captions, and helper text</Small>
                            <div>
                                <Code>Code — Inline code snippets</Code>
                            </div>
                        </div>
                    </Card>
                </section>

                {/* Buttons */}
                <section>
                    <Label className="mb-6 block">Buttons</Label>
                    <Card padding="lg">
                        <div className="space-y-8">
                            {/* Variants */}
                            <div>
                                <Small className="block mb-4">Variants</Small>
                                <div className="flex flex-wrap gap-4">
                                    <Button variant="primary">Primary</Button>
                                    <Button variant="secondary">Secondary</Button>
                                    <Button variant="outline">Outline</Button>
                                    <Button variant="ghost">Ghost</Button>
                                </div>
                            </div>

                            {/* Sizes */}
                            <div>
                                <Small className="block mb-4">Sizes</Small>
                                <div className="flex flex-wrap items-center gap-4">
                                    <Button size="sm">Small</Button>
                                    <Button size="md">Medium</Button>
                                    <Button size="lg">Large</Button>
                                </div>
                            </div>

                            {/* States */}
                            <div>
                                <Small className="block mb-4">States</Small>
                                <div className="flex flex-wrap gap-4">
                                    <Button isLoading onClick={handleLoadingDemo}>
                                        {isLoading ? 'Loading...' : 'Click for Loading'}
                                    </Button>
                                    <Button disabled>Disabled</Button>
                                    <Button
                                        leftIcon={
                                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
                                            </svg>
                                        }
                                    >
                                        With Icon
                                    </Button>
                                </div>
                            </div>
                        </div>
                    </Card>
                </section>

                {/* Cards */}
                <section>
                    <Label className="mb-6 block">Cards</Label>
                    <div className="grid md:grid-cols-3 gap-6">
                        <Card>
                            <CardHeader>Default Card</CardHeader>
                            <CardContent>
                                <Body variant="secondary">Basic card with header and content sections.</Body>
                            </CardContent>
                        </Card>

                        <Card variant="elevated">
                            <CardHeader action={<Badge variant="success" dot>Live</Badge>}>
                                Elevated Card
                            </CardHeader>
                            <CardContent>
                                <Body variant="secondary">Card with shadow and header action.</Body>
                            </CardContent>
                        </Card>

                        <Card variant="interactive">
                            <CardHeader>Interactive Card</CardHeader>
                            <CardContent>
                                <Body variant="secondary">Hover me to see the lift effect.</Body>
                            </CardContent>
                            <CardFooter>
                                <Button variant="ghost" size="sm">Learn More →</Button>
                            </CardFooter>
                        </Card>
                    </div>
                </section>

                {/* Inputs */}
                <section>
                    <Label className="mb-6 block">Form Inputs</Label>
                    <Card padding="lg">
                        <div className="grid md:grid-cols-2 gap-8">
                            <Input
                                label="Default Input"
                                placeholder="Enter text..."
                                value={inputValue}
                                onChange={(e) => setInputValue(e.target.value)}
                            />
                            <Input
                                label="With Helper Text"
                                placeholder="Enter email..."
                                helperText="We'll never share your email."
                            />
                            <Input
                                label="Error State"
                                placeholder="Enter password..."
                                error="Password must be at least 8 characters"
                            />
                            <Input
                                label="With Icon"
                                placeholder="Search..."
                                leftIcon={
                                    <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                                    </svg>
                                }
                            />
                            <div className="md:col-span-2">
                                <Textarea
                                    label="Textarea"
                                    placeholder="Enter a longer description..."
                                    rows={3}
                                />
                            </div>
                        </div>
                    </Card>
                </section>

                {/* Badges */}
                <section>
                    <Label className="mb-6 block">Badges & Pills</Label>
                    <Card padding="lg">
                        <div className="space-y-6">
                            <div>
                                <Small className="block mb-4">Badges</Small>
                                <div className="flex flex-wrap gap-3">
                                    <Badge>Default</Badge>
                                    <Badge variant="primary">Primary</Badge>
                                    <Badge variant="success">Success</Badge>
                                    <Badge variant="warning">Warning</Badge>
                                    <Badge variant="error">Error</Badge>
                                    <Badge variant="info">Info</Badge>
                                </div>
                            </div>
                            <div>
                                <Small className="block mb-4">With Status Dot</Small>
                                <div className="flex flex-wrap gap-3">
                                    <Badge variant="success" dot>Online</Badge>
                                    <Badge variant="warning" dot>Pending</Badge>
                                    <Badge variant="error" dot>Offline</Badge>
                                </div>
                            </div>
                            <div>
                                <Small className="block mb-4">Pills</Small>
                                <div className="flex flex-wrap gap-3">
                                    <Pill>Casual</Pill>
                                    <Pill variant="primary">Streetwear</Pill>
                                    <Pill variant="success">In Stock</Pill>
                                </div>
                            </div>
                        </div>
                    </Card>
                </section>

                {/* Loading States */}
                <section>
                    <Label className="mb-6 block">Loading States</Label>
                    <Card padding="lg">
                        <div className="space-y-8">
                            <div>
                                <Small className="block mb-4">Spinners</Small>
                                <div className="flex items-center gap-6">
                                    <Spinner size="sm" />
                                    <Spinner size="md" />
                                    <Spinner size="lg" />
                                    <Spinner size="xl" />
                                    <Spinner size="md" label="Loading..." />
                                </div>
                            </div>
                            <div>
                                <Small className="block mb-4">Skeletons</Small>
                                <div className="space-y-3">
                                    <Skeleton variant="text" width="60%" />
                                    <Skeleton variant="text" width="80%" />
                                    <div className="flex gap-4 items-center">
                                        <Skeleton variant="circular" width={48} height={48} />
                                        <div className="flex-1 space-y-2">
                                            <Skeleton variant="text" width="40%" />
                                            <Skeleton variant="text" width="60%" />
                                        </div>
                                    </div>
                                    <Skeleton variant="rectangular" height={120} />
                                </div>
                            </div>
                        </div>
                    </Card>
                </section>
            </main>

            {/* Footer */}
            <footer className="border-t border-white/10 py-8 mt-16">
                <div className="container-swiss">
                    <Body variant="muted" className="text-center">
                        Culture Circle Design System — Swiss/International Style
                    </Body>
                </div>
            </footer>
        </div>
    );
}

// Helper component for color swatches
function ColorSwatch({ color, label, hex }: { color: string; label: string; hex: string }) {
    return (
        <div className="space-y-2">
            <div className={`h-16 rounded-md ${color} border border-white/10`} />
            <div>
                <Small className="block">{label}</Small>
                <Code>{hex}</Code>
            </div>
        </div>
    );
}
